from urllib.parse import quote
import xml.etree.ElementTree as ET

import requests
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme

from ..models import User, UserProfile

CAS_NS = {"cas": "http://www.yale.edu/tp/cas"}

NON_FASILKOM_SSO_MESSAGE = (
    "Akses penuh SSO dikhususkan untuk sivitas Fasilkom UI. "
    "Kamu tetap bisa masuk dengan Google sebagai Viewer untuk membaca materi."
)


def _get_xml_child_text(parent, tag_name: str) -> str:
    if parent is None:
        return ""
    elem = parent.find(f"cas:{tag_name}", CAS_NS)
    if elem is None:
        elem = parent.find(tag_name)
    return (elem.text or "").strip() if elem is not None else ""


def parse_cas_xml_response(xml_content: str) -> dict | None:
    """
    Mem-parsing respons XML CAS 2.0 (namespace http://www.yale.edu/tp/cas).
    Mengembalikan dict atribut user jika cas:authenticationSuccess valid, atau None jika gagal.
    """
    if not xml_content or not xml_content.strip():
        return None

    cleaned_xml = xml_content.lstrip("\ufeff").strip()
    try:
        root = ET.fromstring(cleaned_xml)
    except ET.ParseError:
        return None

    auth_success = root.find("cas:authenticationSuccess", CAS_NS)
    if auth_success is None:
        auth_success = root.find("authenticationSuccess")
    if auth_success is None:
        return None

    cas_user = _get_xml_child_text(auth_success, "user")
    if not cas_user:
        return None

    attrs_elem = auth_success.find("cas:attributes", CAS_NS)
    if attrs_elem is None:
        attrs_elem = auth_success.find("attributes")

    nama = _get_xml_child_text(attrs_elem, "nama") or _get_xml_child_text(
        attrs_elem, "ldap_cn"
    )
    npm = _get_xml_child_text(attrs_elem, "npm")
    nip = _get_xml_child_text(attrs_elem, "nip")
    kd_org = _get_xml_child_text(attrs_elem, "kd_org")
    peran_user = _get_xml_child_text(attrs_elem, "peran_user")

    return {
        "username": cas_user,
        "nama": nama,
        "npm": npm,
        "nip": nip,
        "kd_org": kd_org,
        "peran_user": peran_user,
    }


def _upsert_sso_user_and_profile(cas_data: dict) -> User:
    cas_user = cas_data["username"].strip().lower()
    sso_username = f"sso_{cas_user}"[:150]
    sso_email = f"{cas_user}@ui.ac.id"
    nama = cas_data.get("nama", "").strip()
    npm_or_nip = (cas_data.get("npm") or cas_data.get("nip") or "").strip()
    kd_org = cas_data.get("kd_org", "").strip()

    first_name = ""
    last_name = ""
    if nama:
        parts = nama.split(None, 1)
        first_name = parts[0][:150]
        last_name = parts[1][:150] if len(parts) > 1 else ""

    user = (
        User.objects.filter(username=sso_username).first()
        or User.objects.filter(profile__sso_username=cas_user).first()
        or User.objects.filter(email__iexact=sso_email).first()
    )

    if user is None:
        user = User(
            username=sso_username,
            email=sso_email,
            first_name=first_name,
            last_name=last_name,
            is_active=True,
            is_verified=True,
        )
        user.set_unusable_password()
        user.save()
    else:
        updated_fields = []
        if not user.is_active:
            user.is_active = True
            updated_fields.append("is_active")
        if not user.is_verified:
            user.is_verified = True
            updated_fields.append("is_verified")
        if first_name and user.first_name != first_name:
            user.first_name = first_name
            updated_fields.append("first_name")
        if nama and user.last_name != last_name:
            user.last_name = last_name
            updated_fields.append("last_name")
        if user.otp_code is not None:
            user.otp_code = None
            updated_fields.append("otp_code")
        if updated_fields:
            user.save(update_fields=updated_fields)

    UserProfile.objects.update_or_create(
        user=user,
        defaults={
            "is_sso_verified": True,
            "sso_username": cas_user[:100],
            "full_name": nama[:150],
            "npm": npm_or_nip[:30],
            "kd_org": kd_org[:50],
        },
    )
    return user


def sso_login_view(request):
    """
    Menyimpan parameter next secara aman di session (tanpa mengotori parameter service CAS)
    lalu mengarahkan browser ke halaman login SSO UI CAS 2.0.
    """
    raw_next = (request.GET.get("next") or "").strip()
    if raw_next and url_has_allowed_host_and_scheme(
        raw_next,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        request.session["sso_next_url"] = raw_next
    else:
        request.session.pop("sso_next_url", None)

    service_url = request.build_absolute_uri(reverse("sso_callback"))
    cas_base = getattr(settings, "SSO_UI_CAS_URL", "https://sso.ui.ac.id/cas2").rstrip(
        "/"
    )
    cas_login_url = f"{cas_base}/login?service={quote(service_url, safe='')}"
    return redirect(cas_login_url)


def sso_callback_view(request):
    """
    Menerima tiket CAS 2.0 dari SSO UI, memvalidasi via Google Apps Script Relay
    (atau langsung ke CAS jika relay kosong), memeriksa kd_org Fasilkom UI (12.01),
    dan mengautentikasi sesi pengguna.
    """
    ticket = (request.GET.get("ticket") or "").strip()
    if not ticket:
        messages.error(
            request,
            "Tiket autentikasi SSO UI tidak ditemukan. Silakan coba masuk kembali.",
        )
        return redirect("login")

    service_url = request.build_absolute_uri(reverse("sso_callback"))
    relay_url = getattr(settings, "SSO_RELAY_URL", "").strip()
    relay_secret = getattr(settings, "SSO_RELAY_SECRET", "").strip()
    cas_base = getattr(settings, "SSO_UI_CAS_URL", "https://sso.ui.ac.id/cas2").rstrip(
        "/"
    )

    try:
        if relay_url:
            resp = requests.get(
                relay_url,
                params={
                    "key": relay_secret,
                    "ticket": ticket,
                    "service": service_url,
                },
                timeout=15,
                allow_redirects=True,
            )
        else:
            resp = requests.get(
                f"{cas_base}/serviceValidate",
                params={
                    "ticket": ticket,
                    "service": service_url,
                },
                timeout=15,
                allow_redirects=True,
            )
        resp.raise_for_status()
        xml_text = resp.text
    except requests.RequestException:
        messages.error(
            request,
            "Gagal terhubung ke layanan verifikasi SSO UI. Silakan coba lagi atau masuk dengan Google sebagai Viewer.",
        )
        return redirect("login")

    cas_data = parse_cas_xml_response(xml_text)
    if cas_data is None:
        messages.error(
            request,
            "Validasi tiket SSO UI gagal atau sudah kedaluwarsa. Silakan coba masuk kembali.",
        )
        return redirect("login")

    kd_org = cas_data.get("kd_org", "").strip()
    if getattr(settings, "SSO_FASILKOM_ONLY", True):
        if not kd_org.endswith("12.01"):
            messages.warning(request, NON_FASILKOM_SSO_MESSAGE)
            return redirect("login")

    # Ambil sso_next_url sebelum login() dipanggil karena pergantian user akan me-flush session lama
    raw_next_url = request.session.pop("sso_next_url", "/") or "/"
    if not url_has_allowed_host_and_scheme(
        raw_next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        raw_next_url = "/"

    user = _upsert_sso_user_and_profile(cas_data)
    login(request, user, backend="django.contrib.auth.backends.ModelBackend")

    display_name = user.first_name or cas_data["username"]
    messages.success(
        request,
        f"Selamat datang, {display_name}! Akun SSO Fasilkom UI terverifikasi dengan akses penuh.",
    )
    return redirect(raw_next_url)
