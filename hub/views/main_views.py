from django.db.models import Avg, Count, Q
from django.shortcuts import render
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from ..models import Resource
from ..services.nlp_engine import CUSTOM_STOPWORDS, find_page_snippet


def index_view(request):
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

    if prodi:
        resources = resources.filter(prodi=prodi)
    if semester.isdigit():
        resources = resources.filter(semester=int(semester))
    if doc_type:
        resources = resources.filter(doc_type=doc_type)

    results = list(resources)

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

    context = {
        "resources": results,
        "query": query,
        "selected_prodi": prodi,
        "selected_semester": semester,
        "selected_doc_type": doc_type,
        "prodi_choices": Resource.PRODI_CHOICES,
        "doc_type_choices": Resource.DOC_TYPE_CHOICES,
    }
    return render(request, "hub/index.html", context)
