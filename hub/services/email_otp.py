import random
from datetime import timedelta
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone


def is_valid_ui_email(email: str) -> bool:
    email = email.strip().lower()
    return email.endswith("@ui.ac.id") and len(email.split("@")[0]) > 0


def generate_and_send_otp(user) -> str:
    otp = f"{random.randint(100000, 999999)}"
    user.otp_code = otp
    user.otp_expires_at = timezone.now() + timedelta(minutes=10)
    user.save(update_fields=["otp_code", "otp_expires_at"])

    subject = "Kode Verifikasi OTP - Academic Knowledge Hub Fasilkom UI"
    message = (
        f"Halo {user.username},\n\n"
        f"Kode OTP untuk mengaktifkan akun Academic Knowledge Hub kamu adalah: {otp}\n"
        f"Kode ini berlaku selama 10 menit."
    )

    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )
    return otp