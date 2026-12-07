from django.contrib.auth.decorators import login_required
from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Avg, Count
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from ..models import Bookmark, Resource, Review
from ..permissions import is_sso_verified_user
from ..translations import get_lang, get_translations


def _wants_json(request) -> bool:
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return True
    accept = request.headers.get("Accept", "")
    return "application/json" in accept and "text/html" not in accept


@login_required(login_url="login")
@require_POST
def toggle_bookmark_view(request, pk: int):
    """
    Menambah atau menghapus bookmark materi pada Daftar Belajar pengguna.
    Tersedia bagi seluruh pengguna terautentikasi (Google Viewer maupun SSO Verified).
    """
    resource = get_object_or_404(Resource, pk=pk)
    deleted_count, _ = Bookmark.objects.filter(
        user=request.user, resource=resource
    ).delete()
    bookmarked = deleted_count == 0
    if bookmarked:
        Bookmark.objects.create(user=request.user, resource=resource)

    total_count = resource.bookmarked_by.count()
    t = get_translations(get_lang(request))

    if _wants_json(request):
        return JsonResponse(
            {
                "bookmarked": bookmarked,
                "count": total_count,
                "label": t["bookmark_saved"] if bookmarked else t["bookmark_save"],
                "toast": (
                    t["bookmark_added_toast"]
                    if bookmarked
                    else t["bookmark_removed_toast"]
                ),
            }
        )

    next_url = (
        request.POST.get("next") or request.META.get("HTTP_REFERER") or ""
    ).strip()
    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return redirect(next_url)

    return redirect(reverse("resource_detail", kwargs={"pk": resource.pk}))


@login_required(login_url="login")
def profile_view(request):
    """
    Menampilkan kartu profil pengguna, statistik kontribusi, tab Daftar Belajar (Saved),
    dan tab Kontribusi Saya (My Uploads).
    """
    user = request.user
    is_sso = is_sso_verified_user(user)
    try:
        profile = user.profile
    except ObjectDoesNotExist:
        profile = None

    display_name = (
        (profile.full_name if profile and profile.full_name else "")
        or user.get_full_name()
        or user.username
    )
    npm = profile.npm if profile and profile.npm else ""

    bookmarks = list(
        Bookmark.objects.filter(user=user)
        .select_related("resource", "resource__uploader", "resource__uploader__profile")
        .annotate(
            avg_rating_raw=Avg("resource__reviews__rating"),
            review_count=Count("resource__reviews"),
        )
        .order_by("-created_at")
    )
    for bm in bookmarks:
        bm.avg_rating_val = (
            round(float(bm.avg_rating_raw), 1)
            if bm.review_count and bm.avg_rating_raw is not None
            else None
        )

    my_uploads = list(
        Resource.objects.filter(uploader=user)
        .annotate(
            avg_rating_raw=Avg("reviews__rating"),
            review_count=Count("reviews"),
        )
        .order_by("-created_at")
    )
    for res in my_uploads:
        res.avg_rating_val = (
            round(float(res.avg_rating_raw), 1)
            if res.review_count and res.avg_rating_raw is not None
            else None
        )

    upload_count = len(my_uploads)
    total_downloads = sum(res.download_count for res in my_uploads)
    overall_avg_raw = Review.objects.filter(resource__uploader=user).aggregate(
        avg=Avg("rating")
    )["avg"]
    overall_avg_rating = (
        round(float(overall_avg_raw), 1) if overall_avg_raw is not None else None
    )

    active_tab = "uploads" if request.GET.get("tab") == "uploads" else "saved"

    context = {
        "display_name": display_name,
        "npm": npm,
        "active_tab": active_tab,
        "bookmarks": bookmarks,
        "saved_count": len(bookmarks),
        "my_uploads": my_uploads,
        "upload_count": upload_count,
        "total_downloads": total_downloads,
        "overall_avg_rating": overall_avg_rating if is_sso else None,
    }
    return render(request, "hub/profile.html", context)
