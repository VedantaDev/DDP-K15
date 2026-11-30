from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from ..forms import OTPVerifyForm, RegisterForm, ResourceUploadForm
from ..models import Resource, User
from ..services.email_otp import generate_and_send_otp
from ..services.nlp_engine import check_duplicate, extract_auto_tags
from ..services.pdf_parser import extract_pdf_by_page


def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data["password"])
            user.is_verified = False
            user.save()

            generate_and_send_otp(user)
            request.session["pending_user_id"] = user.id
            messages.info(request, f"Kode OTP 6 digit telah dikirim ke {user.email} (cek terminal saat tes lokal).")
            return redirect("verify_otp")
    else:
        form = RegisterForm()
    return render(request, "hub/auth.html", {"form": form, "mode": "register"})


def verify_otp_view(request):
    user_id = request.session.get("pending_user_id")
    if not user_id:
        return redirect("login")

    user = get_object_or_404(User, id=user_id)

    if request.GET.get("resend") == "1":
        generate_and_send_otp(user)
        messages.info(request, "Kode OTP baru telah dikirim ulang.")
        return redirect("verify_otp")

    if request.method == "POST":
        form = OTPVerifyForm(request.POST)
        if form.is_valid():
            if user.is_otp_valid(form.cleaned_data["otp_code"]):
                user.is_verified = True
                user.otp_code = None
                user.save(update_fields=["is_verified", "otp_code"])
                del request.session["pending_user_id"]
                login(request, user)
                messages.success(request, "Akun @ui.ac.id berhasil diverifikasi!")
                return redirect("index")
            messages.error(request, "Kode OTP salah atau sudah kedaluwarsa.")
    else:
        form = OTPVerifyForm()
    return render(request, "hub/auth.html", {"form": form, "mode": "otp", "pending_email": user.email})


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)

        if user is not None:
            if not user.is_verified:
                generate_and_send_otp(user)
                request.session["pending_user_id"] = user.id
                messages.warning(request, "Akun belum terverifikasi. Masukkan kode OTP baru yang telah dikirim.")
                return redirect("verify_otp")
            login(request, user)
            return redirect("index")
        messages.error(request, "Username atau password salah.")
    return render(request, "hub/auth.html", {"mode": "login"})


def logout_view(request):
    logout(request)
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