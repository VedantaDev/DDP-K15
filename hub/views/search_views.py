from django.contrib import messages
from django.db.models import Avg
from django.shortcuts import get_object_or_404, redirect, render

from ..forms import ReviewForm
from ..models import Resource, Review


def resource_detail_view(request, pk):
    resource = get_object_or_404(Resource, pk=pk)
    reviews = resource.reviews.select_related("user").order_by("-created_at")

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect("login")
        form = ReviewForm(request.POST)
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
            messages.success(request, "Ulasan dan status relevansi silabus berhasil disimpan.")
            return redirect("resource_detail", pk=pk)
    else:
        form = ReviewForm()

    total_reviews = reviews.count()
    avg_rating = reviews.aggregate(Avg("rating"))["rating__avg"]
    relevant_count = reviews.filter(is_still_relevant=True).count()
    relevance_pct = round((relevant_count / total_reviews) * 100) if total_reviews > 0 else 100

    context = {
        "resource": resource,
        "reviews": reviews,
        "form": form,
        "avg_rating": round(avg_rating, 1) if avg_rating else 0,
        "relevance_pct": relevance_pct,
        "total_reviews": total_reviews,
    }
    return render(request, "hub/detail.html", context)