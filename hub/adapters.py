from allauth.account.utils import user_email, user_username
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter

from .models import User


class GoogleSocialAccountAdapter(DefaultSocialAccountAdapter):
    """
    Menyesuaikan alur Google OAuth 2.0 dengan custom AUTH_USER_MODEL = 'hub.User'.
    Setiap akun Google (@gmail.com, @ui.ac.id, dll.) otomatis aktif & terverifikasi
    tanpa memerlukan alur OTP email manual.
    """

    def populate_user(self, request, sociallogin, data):
        user = super().populate_user(request, sociallogin, data)
        email = (user_email(user) or data.get("email") or "").strip().lower()
        if email:
            user_email(user, email)
            if not user_username(user):
                user_username(user, email.split("@")[0])

        user.is_active = True
        user.is_verified = True
        user.otp_code = None
        user.otp_expires_at = None
        return user

    def pre_social_login(self, request, sociallogin):
        # Jika akun sosial sudah terhubung sebelumnya, pastikan tetap aktif & terverifikasi
        if sociallogin.is_existing:
            user = sociallogin.user
            updated_fields = []
            if not user.is_verified:
                user.is_verified = True
                updated_fields.append("is_verified")
            if not user.is_active:
                user.is_active = True
                updated_fields.append("is_active")
            if user.otp_code is not None:
                user.otp_code = None
                updated_fields.append("otp_code")
            if updated_fields:
                user.save(update_fields=updated_fields)
            return

        # Hubungkan otomatis jika email sudah terdaftar pada hub.User (email bersifat unique)
        email = (sociallogin.user.email or "").strip().lower()
        if not email and sociallogin.email_addresses:
            email = sociallogin.email_addresses[0].email.strip().lower()

        if email:
            existing_user = User.objects.filter(email__iexact=email).first()
            if existing_user:
                updated_fields = []
                if not existing_user.is_verified:
                    existing_user.is_verified = True
                    updated_fields.append("is_verified")
                if not existing_user.is_active:
                    existing_user.is_active = True
                    updated_fields.append("is_active")
                if existing_user.otp_code is not None:
                    existing_user.otp_code = None
                    updated_fields.append("otp_code")
                if updated_fields:
                    existing_user.save(update_fields=updated_fields)
                sociallogin.connect(request, existing_user)

    def save_user(self, request, sociallogin, form=None):
        user = super().save_user(request, sociallogin, form=form)
        updated_fields = []
        if not user.is_verified:
            user.is_verified = True
            updated_fields.append("is_verified")
        if not user.is_active:
            user.is_active = True
            updated_fields.append("is_active")
        if user.otp_code is not None:
            user.otp_code = None
            updated_fields.append("otp_code")
        if updated_fields:
            user.save(update_fields=updated_fields)
        return user
