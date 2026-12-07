from functools import wraps
from urllib.parse import quote

from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import ObjectDoesNotExist
from django.http import JsonResponse
from django.shortcuts import render
from django.urls import reverse

from .translations import tr

SSO_VERIFIED_REQUIRED_MESSAGE = (
    "Fitur ini khusus sivitas Fasilkom UI terverifikasi. "
    "Masuk dengan SSO UI untuk akses penuh."
)


def is_sso_verified_user(user) -> bool:
    """
    Mengembalikan True jika user sudah login dan merupakan superuser
    atau memiliki UserProfile dengan is_sso_verified=True.
    """
    if not user or not getattr(user, "is_authenticated", False):
        return False
    if getattr(user, "is_superuser", False):
        return True
    try:
        return bool(user.profile.is_sso_verified)
    except ObjectDoesNotExist:
        return False


def _wants_json_response(request) -> bool:
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return True
    accept = request.headers.get("Accept", "")
    return "application/json" in accept and "text/html" not in accept


def sso_verified_required(view_func):
    """
    Decorator RBAC Lapis 3 (Verified Fasilkom UI Member):
    - Belum login (Tamu) -> redirect ke halaman login (?next=...).
    - Sudah login Google (Viewer, belum SSO) -> tampilkan pesan ramah & respons 403
      (JSON 403 untuk AJAX, atau halaman penjelasan ramah berstatus 403 untuk browser).
    - User SSO Fasilkom UI / Superuser -> izinkan akses penuh.
    """

    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            next_target = (
                request.get_full_path() if request.method == "GET" else request.path
            )
            return redirect_to_login(next_target, login_url=reverse("login"))

        if is_sso_verified_user(request.user):
            return view_func(request, *args, **kwargs)

        next_target = (
            request.get_full_path() if request.method == "GET" else request.path
        )
        sso_url = f"{reverse('sso_login')}?next={quote(next_target, safe='')}"

        msg_text = tr(request, "msg_sso_required")
        if _wants_json_response(request):
            return JsonResponse(
                {
                    "detail": msg_text,
                    "sso_login_url": sso_url,
                },
                status=403,
            )

        messages.warning(request, msg_text)
        return render(
            request,
            "hub/sso_required.html",
            {
                "next_url": next_target,
                "sso_login_url": sso_url,
            },
            status=403,
        )

    return _wrapped_view
