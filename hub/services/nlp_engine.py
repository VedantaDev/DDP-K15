import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

CUSTOM_STOPWORDS = [
    "yang", "untuk", "dengan", "dari", "pada", "adalah", "sebagai",
    "dalam", "atau", "dan", "ini", "itu", "jika", "maka", "akan",
    "dapat", "bisa", "oleh", "the", "and", "for", "with", "that",
    "this", "from", "are", "was", "were", "have", "has",
]


def check_duplicate(new_text: str, existing_resources) -> dict:
    """
    Membandingkan kemiripan teks dokumen baru dengan arsip yang ada.
    >= 0.80: duplikat (tolak), 0.50 - 0.79: mirip (peringatan), < 0.50: aman.
    """
    valid_resources = [res for res in existing_resources if res.full_text]
    if len(new_text.strip()) < 30 or not valid_resources:
        return {"status": "ok", "score": 0.0, "matched_resource": None}

    corpus = [new_text] + [res.full_text for res in valid_resources]
    try:
        vectorizer = TfidfVectorizer(stop_words=CUSTOM_STOPWORDS, max_features=3000)
        tfidf_matrix = vectorizer.fit_transform(corpus)
    except ValueError:
        return {"status": "ok", "score": 0.0, "matched_resource": None}

    similarities = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()
    max_idx = similarities.argmax()
    max_score = float(similarities[max_idx])
    matched = valid_resources[max_idx]

    if max_score >= 0.80:
        return {"status": "duplicate", "score": round(max_score * 100, 1), "matched_resource": matched}
    if max_score >= 0.50:
        return {"status": "similar", "score": round(max_score * 100, 1), "matched_resource": matched}
    return {"status": "ok", "score": round(max_score * 100, 1), "matched_resource": None}


def extract_auto_tags(text: str, top_n: int = 4) -> list[str]:
    """Mengambil kata kunci paling dominan sebagai saran tag otomatis."""
    if len(text.strip()) < 30:
        return []
    try:
        vectorizer = TfidfVectorizer(stop_words=CUSTOM_STOPWORDS, max_features=50)
        tfidf = vectorizer.fit_transform([text])
    except ValueError:
        return []

    scores = zip(vectorizer.get_feature_names_out(), tfidf.toarray()[0])
    sorted_terms = sorted(scores, key=lambda x: x[1], reverse=True)
    return [term for term, _ in sorted_terms[:top_n] if len(term) > 3]


def find_page_snippet(pages_data: list[dict], query: str) -> dict | None:
    """Mencari nomor halaman dan potongan kalimat tempat kata kunci muncul."""
    keywords = [w for w in re.findall(r"\w+", query.lower()) if len(w) > 2]
    if not keywords or not pages_data:
        return None

    for item in pages_data:
        text_lower = item["text"].lower()
        for kw in keywords:
            pos = text_lower.find(kw)
            if pos != -1:
                start = max(0, pos - 60)
                end = min(len(item["text"]), pos + 100)
                snippet = item["text"][start:end].strip()
                return {"page": item["page"], "snippet": f"...{snippet}..."}
    return None