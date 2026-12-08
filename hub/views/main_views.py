from django.contrib import messages
from django.db.models import (
    Avg,
    Count,
    FloatField,
    IntegerField,
    OuterRef,
    Q,
    Subquery,
    Sum,
    Value,
)
from django.db.models.functions import Coalesce
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from ..models import Bookmark, MaterialRequest, Resource, Review, User
from ..services.nlp_engine import CUSTOM_STOPWORDS, find_page_snippet
from ..translations import (
    SUPPORTED_LANGS,
    get_lang,
    translate_doc_type,
    translate_prodi,
)


def set_language_view(request, lang: str):
    """Menyimpan preferensi bahasa ('id' atau 'en') di session lalu kembali ke halaman asal."""
    normalized = (lang or "").strip().lower()
    if normalized in SUPPORTED_LANGS:
        request.session["lang"] = normalized

    referer = (request.META.get("HTTP_REFERER") or "").strip()
    if referer and url_has_allowed_host_and_scheme(
        referer,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return redirect(referer)

    next_param = (request.GET.get("next") or "").strip()
    if next_param and url_has_allowed_host_and_scheme(
        next_param,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return redirect(next_param)

    return redirect("/")


def _get_top_contributors():
    """
    Mengambil maksimal 5 kontributor SSO Fasilkom UI teratas yang memiliki minimal 1 unggahan.
    Menggunakan Subquery berkorelasi agar bebas dari duplikasi baris JOIN antara Resource dan Review.
    """
    upload_count_sq = (
        Resource.objects.filter(uploader=OuterRef("pk"))
        .order_by()
        .values("uploader")
        .annotate(cnt=Count("pk"))
        .values("cnt")
    )
    total_downloads_sq = (
        Resource.objects.filter(uploader=OuterRef("pk"))
        .order_by()
        .values("uploader")
        .annotate(total=Sum("download_count"))
        .values("total")
    )
    avg_rating_sq = (
        Review.objects.filter(resource__uploader=OuterRef("pk"))
        .order_by()
        .values("resource__uploader")
        .annotate(avg=Avg("rating"))
        .values("avg")
    )

    contributors = list(
        User.objects.filter(profile__is_sso_verified=True)
        .select_related("profile")
        .annotate(
            upload_count=Coalesce(
                Subquery(upload_count_sq, output_field=IntegerField()),
                Value(0),
            ),
            avg_rating=Coalesce(
                Subquery(avg_rating_sq, output_field=FloatField()),
                Value(0.0),
            ),
            total_downloads=Coalesce(
                Subquery(total_downloads_sq, output_field=IntegerField()),
                Value(0),
            ),
        )
        .filter(upload_count__gte=1)
        .order_by("-upload_count", "-avg_rating", "-total_downloads", "pk")[:5]
    )

    for person in contributors:
        person.display_name = (
            person.profile.full_name
            or person.get_full_name()
            or person.username
        )
        person.avg_rating_val = (
            round(float(person.avg_rating), 1)
            if person.avg_rating and person.avg_rating > 0
            else None
        )

    return contributors


def index_view(request):
    lang = get_lang(request)
    resources = (
        Resource.objects.select_related("uploader", "uploader__profile")
        .annotate(
            avg_rating_raw=Avg("reviews__rating"),
            review_count=Count("reviews"),
            relevant_review_count=Count(
                "reviews", filter=Q(reviews__is_still_relevant=True)
            ),
        )
        .order_by("-created_at")
    )

    query = request.GET.get("q", "").strip()
    prodi = request.GET.get("prodi", "").strip()
    semester = request.GET.get("semester", "").strip()
    doc_type = request.GET.get("doc_type", "").strip()
    sort_by = request.GET.get("sort", "latest").strip()

    if prodi:
        resources = resources.filter(prodi=prodi)
    if semester.isdigit():
        resources = resources.filter(semester=int(semester))
    if doc_type:
        resources = resources.filter(doc_type=doc_type)

    results = list(resources)

    bookmarked_ids = set()
    if request.user.is_authenticated and results:
        bookmarked_ids = set(
            Bookmark.objects.filter(user=request.user).values_list(
                "resource_id", flat=True
            )
        )

    for res in results:
        total_rev = getattr(res, "review_count", 0) or 0
        res.total_reviews = total_rev
        res.avg_rating_val = (
            round(float(res.avg_rating_raw), 1)
            if total_rev > 0 and res.avg_rating_raw is not None
            else None
        )
        res.relevance_pct = (
            round((res.relevant_review_count / total_rev) * 100)
            if total_rev > 0
            else 100
        )
        res.is_bookmarked = res.pk in bookmarked_ids

    if query and results:
        corpus = [query] + [
            f"{r.title} {r.course_name} {r.tags} {r.full_text}" for r in results
        ]
        try:
            vectorizer = TfidfVectorizer(stop_words=CUSTOM_STOPWORDS)
            tfidf_matrix = vectorizer.fit_transform(corpus)
            scores = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()
        except ValueError:
            scores = [0.0] * len(results)

        scored_results = []
        q_lower = query.lower()
        for res, score in zip(results, scores):
            title_match = q_lower in f"{res.title} {res.course_name} {res.tags}".lower()
            if score > 0.01 or title_match:
                res.relevance_score = round(
                    max(float(score) * 100, 15.0 if title_match else 0.0), 1
                )
                res.snippet_info = find_page_snippet(res.extracted_pages, query)
                scored_results.append(res)

        scored_results.sort(key=lambda x: x.relevance_score, reverse=True)
        results = scored_results

    if sort_by == "popular":
        results.sort(key=lambda x: (x.download_count, x.created_at), reverse=True)
    elif sort_by == "rating":
        results.sort(
            key=lambda x: (x.avg_rating_val or 0.0, x.total_reviews, x.created_at),
            reverse=True,
        )

    prodi_choices = [
        (code, translate_prodi(code, lang)) for code, _ in Resource.PRODI_CHOICES
    ]
    doc_type_choices = [
        (code, translate_doc_type(code, lang))
        for code, _ in Resource.DOC_TYPE_CHOICES
    ]

    context = {
        "selected_sort": sort_by,
        "resources": results,
        "top_contributors": _get_top_contributors(),
        "wishlist_requests":
         MaterialRequest.objects.filter(is_fulfilled=False)[:6],
        "query": query,
        "selected_prodi": prodi,
        "selected_semester": semester,
        "selected_doc_type": doc_type,
        "prodi_choices": prodi_choices,
        "doc_type_choices": doc_type_choices,
    }
    return render(request, "hub/index.html", context)

def request_material_view(request):
    """Menyimpan permintaan materi (wishlist) dari halaman pencarian yang kosong."""
    if request.method == "POST":
        topic = " ".join((request.POST.get("topic") or "").split())
        if topic:
            existing = MaterialRequest.objects.filter(
                topic__iexact=topic, is_fulfilled=False
            ).first()
            if existing:
                existing.request_count += 1
                existing.save(update_fields=["request_count", "updated_at"])
            else:
                MaterialRequest.objects.create(topic=topic)
            messages.success(
                request,
                f'Permintaan materi "{topic}" berhasil masuk ke Wishlist!',
            )
    return redirect("index")