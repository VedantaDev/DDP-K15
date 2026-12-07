import re
import pdfplumber


def extract_pdf_by_page(file_obj) -> dict:
    """Membaca teks PDF per halaman dan menandai jika PDF berupa hasil scan gambar."""
    pages_data = []
    combined_chunks = []

    with pdfplumber.open(file_obj) as pdf:
        for idx, page in enumerate(pdf.pages, start=1):
            raw_text = page.extract_text() or ""
            clean_text = re.sub(r"\s+", " ", raw_text).strip()
            if clean_text:
                pages_data.append({"page": idx, "text": clean_text})
                combined_chunks.append(clean_text)

    if hasattr(file_obj, "seek"):
        file_obj.seek(0)

    full_text = " ".join(combined_chunks)
    return {
        "pages": pages_data,
        "full_text": full_text,
        "is_scanned": len(full_text) < 30,
    }