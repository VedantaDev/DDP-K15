from .permissions import is_sso_verified_user


def sso_context(request):
    """Menyediakan status is_sso_verified secara global di seluruh template."""
    user = getattr(request, "user", None)
    return {
        "is_sso_verified": is_sso_verified_user(user),
    }
