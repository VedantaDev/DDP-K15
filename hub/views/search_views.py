import os

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, F
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.clickjacking import xframe_options_sameorigin

from ..forms import ReviewForm
from ..models import Bookmark, Resource, Review
from ..permissions import sso_verified_required
from ..translations import tr


def _open_resource_pdf_or_404(resource: Resource):
    if not resource.file:
        raise Http404("Berkas PDF tidak ditemukan.")
    try:
        return resource.file.open("rb")
    except FileNotFoundError as exc:
        raise Http404("Berkas PDF tidak ditemukan di penyimpanan server.") from exc


def _render_resource_detail(request, resource, reviews, user_review, form):
    total_reviews = reviews.count()
    avg_rating = reviews.aggregate(Avg("rating"))["rating__avg"]
    relevant_count = reviews.filter(is_still_relevant=True).count()
    outdated_count = total_reviews - relevant_count
    relevance_pct = (
        round((relevant_count / total_reviews) * 100) if total_reviews > 0 else 100
    )

    is_bookmarked = (
        Bookmark.objects.filter(user=request.user, resource=resource).exists()
        if request.user.is_authenticated
        else False
    )

    context = {
        "resource": resource,
        "reviews": reviews,
        "user_review": user_review,
        "form": form,
        "avg_rating": round(avg_rating, 1) if avg_rating else 0,
        "relevance_pct": relevance_pct,
        "relevant_count": relevant_count,
        "outdated_count": outdated_count,
        "total_reviews": total_reviews,
        "is_bookmarked": is_bookmarked,
        "bookmark_count": resource.bookmarked_by.count(),
    }
    return render(request, "hub/detail.html", context)


@sso_verified_required
def _handle_resource_feedback_post(request, resource, reviews, user_review):
    quick_vote = request.POST.get("quick_vote", "").strip()
    if quick_vote in ("relevant", "outdated"):
        is_rel = quick_vote == "relevant"
        Review.objects.update_or_create(
            resource=resource,
            user=request.user,
            defaults={
                "rating": user_review.rating if user_review else 5,
                "comment": user_review.comment if user_review else "",
                "is_still_relevant": is_rel,
            },
        )
        messages.success(
            request,
            tr(request, "msg_vote_relevant" if is_rel else "msg_vote_outdated"),
            extra_tags="celebrate review",
        )
        return redirect("resource_detail", pk=resource.pk)

    form = ReviewForm(request.POST, instance=user_review)
    if form.is_valid():
        Review.objects.update_or_create(
            resource=resource,
            user=request.user,
            defaults={
                "rating": form.cleaned_data["rating"],
                "comment": form.cleaned_data["comment"],
                "is_still_relevant": form.cleaned_data["is_still_relevant"],
            },
        )
        messages.success(
            request,
            tr(request, "msg_review_saved"),
            extra_tags="celebrate review",
        )
        return redirect("resource_detail", pk=resource.pk)

    return _render_resource_detail(request, resource, reviews, user_review, form)


@login_required(login_url="login")
def resource_detail_view(request, pk):
    resource = get_object_or_404(
        Resource.objects.select_related("uploader", "uploader__profile"), pk=pk
    )
    reviews = resource.reviews.select_related("user", "user__profile").order_by(
        "-created_at"
    )
    user_review = reviews.filter(user=request.user).first()

    if request.method == "POST":
        return _handle_resource_feedback_post(request, resource, reviews, user_review)

    form = ReviewForm(instance=user_review)
    return _render_resource_detail(request, resource, reviews, user_review, form)


@login_required(login_url="login")
@xframe_options_sameorigin
def resource_pdf_preview_view(request, pk):
    """Menyajikan stream PDF secara inline untuk Viewer (Google) maupun Verified Member (SSO UI)."""
    resource = get_object_or_404(Resource, pk=pk)
    pdf_handle = _open_resource_pdf_or_404(resource)
    filename = os.path.basename(resource.file.name) or f"materi-{resource.pk}.pdf"
    return FileResponse(
        pdf_handle,
        as_attachment=False,
        filename=filename,
        content_type="application/pdf",
    )


@sso_verified_required
def resource_pdf_download_view(request, pk):
    """Menyajikan unduhan PDF (attachment) khusus sivitas Fasilkom UI terverifikasi SSO UI."""
    resource = get_object_or_404(Resource, pk=pk)
    pdf_handle = _open_resource_pdf_or_404(resource)
    Resource.objects.filter(pk=resource.pk).update(
        download_count=F("download_count") + 1
    )
    filename = os.path.basename(resource.file.name) or f"materi-{resource.pk}.pdf"
    return FileResponse(
        pdf_handle,
        as_attachment=True,
        filename=filename,
        content_type="application/pdf",
    )
