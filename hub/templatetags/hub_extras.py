from django import template

from ..translations import translate_doc_type, translate_prodi

register = template.Library()


@register.filter
def prodi_label(resource_or_code, lang: str = "id") -> str:
    code = getattr(resource_or_code, "prodi", resource_or_code)
    return translate_prodi(str(code), lang or "id")


@register.filter
def doc_type_label(resource_or_code, lang: str = "id") -> str:
    code = getattr(resource_or_code, "doc_type", resource_or_code)
    return translate_doc_type(str(code), lang or "id")
