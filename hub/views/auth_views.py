import os
from urllib.parse import urlsplit

from django.contrib import messages
from django.contrib.auth import logout
from django.shortcuts import redirect, render
from django.urls import Resolver404, resolve, reverse
from django.utils.http import url_has_allowed_host_and_scheme

from ..forms import ResourceUploadForm
from ..models import Resource
from ..permissions import is_sso_verified_user, sso_verified_required
from ..services.nlp_engine import check_duplicate, extract_auto_tags
from ..services.pdf_parser import extract_pdf_by_page


def _get_safe_next_url(request) -> str:
    next_url = (request.GET.get("next") or request.POST.get("next") or "").strip()
    if next_url and url_has_allowed_host_and_scheme(
        next_url, allowed_hosts={request.get_host()}
    ):
        return next_url
    return ""


def _redirect_to_login_preserving_next(request):
    login_url = reverse("login")
    next_url = _get_safe_next_url(request)
    if next_url:
        return redirect(f"{login_url}?next={next_url}")
    return redirect("login")


def _describe_locked_destination(next_url: str) -> tuple[str, str]:
    """Mengembalikan (lock_reason, locked_resource_title) berdasarkan URL tujuan."""
    if not next_url:
        return "", ""

    path = urlsplit(next_url).path
    try:
        match = resolve(path)
    except Resolver404:
        return "generic", ""

    if match.url_name in (
        "resource_detail",
        "resource_pdf_preview",
    ):
        pk = match.kwargs.get("pk")
        res = Resource.objects.filter(pk=pk).only("title").first() if pk else None
        return "detail", (res.title if res else "")

    if match.url_name == "resource_pdf_download":
        pk = match.kwargs.get("pk")
        res = Resource.objects.filter(pk=pk).only("title").first() if pk else None
        return "download", (res.title if res else "")

    if match.url_name == "upload_resource":
        return "upload", ""

    return "generic", ""


def register_view(request):
    """Dialihkan ke halaman login tunggal Google OAuth 2.0."""
    return _redirect_to_login_preserving_next(request)


def verify_otp_view(request):
    """Dialihkan ke halaman login tunggal Google OAuth 2.0 (OTP tidak lagi diperlukan)."""
    return _redirect_to_login_preserving_next(request)


def login_view(request):
    next_url = _get_safe_next_url(request)
    if request.user.is_authenticated and is_sso_verified_user(request.user):
        return redirect(next_url or "index")

    lock_reason, locked_resource_title = _describe_locked_destination(next_url)
    google_configured = bool(
        os.getenv("GOOGLE_CLIENT_ID", "").strip()
        and os.getenv("GOOGLE_CLIENT_SECRET", "").strip()
    )
    return render(
        request,
        "hub/auth.html",
        {
            "google_configured": google_configured,
            "next_url": next_url,
            "lock_reason": lock_reason,
            "locked_resource_title": locked_resource_title,
        },
    )


def logout_view(request):
    logout(request)
    messages.info(
        request, "Kamu sudah keluar dari akun. Masuk lagi untuk membuka file PDF."
    )
    return redirect("index")


@sso_verified_required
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
                    f"Catatan: Dokumen memiliki kemiripan {dup_result['score']}% dengan '{matched.title}', namun tetap dipublikasikan.",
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
            messages.success(
                request,
                "Yeay! Materi dan tugas berhasil dikumpulkan serta diindeks ke katalog TemanPacil!",
                extra_tags="celebrate",
            )
            return redirect("resource_detail", pk=resource.pk)
    else:
        form = ResourceUploadForm()
    return render(request, "hub/upload.html", {"form": form})
