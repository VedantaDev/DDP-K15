import os

from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme

from ..forms import ResourceUploadForm
from ..models import Resource
from ..services.nlp_engine import check_duplicate, extract_auto_tags
from ..services.pdf_parser import extract_pdf_by_page


def _redirect_to_login_preserving_next(request):
    login_url = reverse("login")
    next_url = request.GET.get("next", "")
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(f"{login_url}?next={next_url}")
    return redirect("login")


def register_view(request):
    """Dialihkan ke halaman login tunggal Google OAuth 2.0."""
    return _redirect_to_login_preserving_next(request)


def verify_otp_view(request):
    """Dialihkan ke halaman login tunggal Google OAuth 2.0 (OTP tidak lagi diperlukan)."""
    return _redirect_to_login_preserving_next(request)


def login_view(request):
    if request.user.is_authenticated:
        next_url = request.GET.get("next", "")
        if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
            return redirect(next_url)
        return redirect("index")

    google_configured = bool(
        os.getenv("GOOGLE_CLIENT_ID", "").strip()
        and os.getenv("GOOGLE_CLIENT_SECRET", "").strip()
    )
    return render(request, "hub/auth.html", {"google_configured": google_configured})


def logout_view(request):
    logout(request)
    messages.info(request, "Anda telah keluar dari akun Google.")
    return redirect("index")


@login_required(login_url="login")
def upload_resource_view(request):
    if request.method == "POST":
        form = ResourceUploadForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_file = request.FILES["file"]
            parsed = extract_pdf_by_page(uploaded_file)

            dup_result = check_duplicate(parsed["full_text"], Resource.objects.all())
            if dup_result["status"] == "duplicate":
                matched = dup_result["matched_resource"]
                messages.error(
                    request,
                    f"Upload ditolak: Dokumen terdeteksi duplikat ({dup_result['score']}% mirip) dengan '{matched.title}'.",
                )
                return render(request, "hub/upload.html", {"form": form})

            if dup_result["status"] == "similar":
                matched = dup_result["matched_resource"]
                messages.warning(
                    request,
                    f"Catatan: Dokumen memiliki kemiripan {dup_result['score']}% dengan '{matched.title}', namun tetap disimpan.",
                )

            resource = form.save(commit=False)
            resource.uploader = request.user
            resource.extracted_pages = parsed["pages"]
            resource.full_text = parsed["full_text"]
            resource.is_scanned_pdf = parsed["is_scanned"]

            if not resource.tags.strip() and parsed["full_text"]:
                auto_tags = extract_auto_tags(parsed["full_text"])
                resource.tags = ", ".join(auto_tags)

            resource.save()
            messages.success(request, "Materi berhasil diunggah dan diindeks ke Academic Knowledge Hub!")
            return redirect("resource_detail", pk=resource.pk)
    else:
        form = ResourceUploadForm()
    return render(request, "hub/upload.html", {"form": form})
