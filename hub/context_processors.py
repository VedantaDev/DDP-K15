from .permissions import is_sso_verified_user
from .translations import OWL_QUOTES_I18N, get_lang, get_translations


def sso_context(request):
    """Menyediakan status is_sso_verified secara global di seluruh template."""
    user = getattr(request, "user", None)
    return {
        "is_sso_verified": is_sso_verified_user(user),
    }


def i18n_context(request):
    """Menyediakan dictionary terjemahan `t` dan `current_lang` di seluruh template."""
    lang = get_lang(request)
    return {
        "current_lang": lang,
        "t": get_translations(lang),
        "owl_quotes": OWL_QUOTES_I18N[lang],
    }
