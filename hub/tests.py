import shutil
import tempfile
from unittest.mock import MagicMock, patch
from urllib.parse import parse_qs, urlparse

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .forms import ResourceUploadForm
from .models import Resource, Review, User, UserProfile


class ProdiChoicesTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls._temp_media = tempfile.mkdtemp()
        cls._override = override_settings(MEDIA_ROOT=cls._temp_media)
        cls._override.enable()

    @classmethod
    def tearDownClass(cls):
        cls._override.disable()
        shutil.rmtree(cls._temp_media, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.user = User.objects.create_user(
            username="tester",
            email="tester@ui.ac.id",
            password="password123",
            is_verified=True,
        )
        UserProfile.objects.create(
            user=self.user,
            is_sso_verified=True,
            sso_username="tester",
            kd_org="01.00.12.01",
        )
        self.ai_resource = Resource.objects.create(
            title="Pengantar Pembelajaran Mesin",
            course_name="Kecerdasan Artifisial Dasar",
            prodi="AI",
            semester=3,
            doc_type="CATATAN",
            file=SimpleUploadedFile("ml.pdf", b"%PDF-1.4\n%", content_type="application/pdf"),
            uploader=self.user,
        )
        self.ilkom_resource = Resource.objects.create(
            title="Struktur Data & Algoritma",
            course_name="SDA",
            prodi="ILKOM",
            semester=2,
            doc_type="RANGKUMAN",
            file=SimpleUploadedFile("sda.pdf", b"%PDF-1.4\n%", content_type="application/pdf"),
            uploader=self.user,
        )

    def test_ai_in_prodi_choices(self):
        self.assertIn(("AI", "Kecerdasan Artifisial (AI)"), Resource.PRODI_CHOICES)
        self.assertEqual(self.ai_resource.get_prodi_display(), "Kecerdasan Artifisial (AI)")

    def test_upload_form_accepts_ai_prodi(self):
        form = ResourceUploadForm(
            data={
                "title": "Deep Learning Notes",
                "course_name": "Pembelajaran Mendalam",
                "prodi": "AI",
                "curriculum_year": "Kurikulum 2024",
                "semester": 5,
                "doc_type": "RANGKUMAN",
                "description": "",
                "tags": "neural network",
            },
            files={
                "file": SimpleUploadedFile("dl.pdf", b"%PDF-1.4\n%", content_type="application/pdf"),
            },
        )
        self.assertTrue(form.is_valid(), form.errors)

    def test_index_filter_and_upload_view_show_ai_option(self):
        resp = self.client.get(reverse("index"), {"prodi": "AI"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Kecerdasan Artifisial (AI)")
        self.assertContains(resp, self.ai_resource.title)
        self.assertNotContains(resp, self.ilkom_resource.title)

        self.client.force_login(self.user)
        upload_resp = self.client.get(reverse("upload_resource"))
        self.assertEqual(upload_resp.status_code, 200)
        self.assertContains(upload_resp, 'value="AI"')
        self.assertContains(upload_resp, "Kecerdasan Artifisial (AI)")


def _make_minimal_pdf_bytes() -> bytes:
    """Create a minimal valid 1-page PDF document that pdfplumber can parse."""
    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n",
        b"4 0 obj\n<< /Length 44 >>\nstream\nBT /F1 12 Tf 20 150 Td (Hello TemanPacil) Tj ET\nendstream\nendobj\n",
        b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
    ]
    header = b"%PDF-1.4\n"
    offsets = []
    body = bytearray(header)
    for obj in objects:
        offsets.append(len(body))
        body.extend(obj)
    xref_pos = len(body)
    body.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("ascii"))
    for off in offsets:
        body.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    body.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )
    return bytes(body)


class ModernEducationUIAndCelebrationTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls._temp_media = tempfile.mkdtemp()
        cls._override = override_settings(MEDIA_ROOT=cls._temp_media)
        cls._override.enable()

    @classmethod
    def tearDownClass(cls):
        cls._override.disable()
        shutil.rmtree(cls._temp_media, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.user = User.objects.create_user(
            username="student1",
            email="student1@ui.ac.id",
            password="password123",
            is_verified=True,
        )
        UserProfile.objects.create(
            user=self.user,
            is_sso_verified=True,
            sso_username="student1",
            kd_org="01.00.12.01",
        )
        self.resource = Resource.objects.create(
            title="Ringkasan Graph & Tree",
            course_name="Struktur Data",
            prodi="ILKOM",
            semester=2,
            doc_type="RANGKUMAN",
            file=SimpleUploadedFile("graph.pdf", b"%PDF-1.4\n%", content_type="application/pdf"),
            uploader=self.user,
        )

    def test_pages_render_modern_ui_assets_and_badges(self):
        index_resp = self.client.get(reverse("index"))
        self.assertEqual(index_resp.status_code, 200)
        self.assertContains(index_resp, "Plus+Jakarta+Sans")
        self.assertContains(index_resp, "Poppins")
        self.assertContains(index_resp, "canvas-confetti")
        self.assertContains(index_resp, "rounded-2xl")
        self.assertContains(index_resp, "status-badge")
        self.assertContains(index_resp, "anim-enter")

        login_resp = self.client.get(reverse("login"))
        self.assertEqual(login_resp.status_code, 200)
        self.assertContains(login_resp, "Continue with Google")
        self.assertContains(login_resp, "rounded-2xl")

        self.client.force_login(self.user)
        upload_resp = self.client.get(reverse("upload_resource"))
        self.assertEqual(upload_resp.status_code, 200)
        self.assertContains(upload_resp, "Kumpulkan Tugas")
        self.assertContains(upload_resp, "csrfmiddlewaretoken")

        detail_resp = self.client.get(reverse("resource_detail", kwargs={"pk": self.resource.pk}))
        self.assertEqual(detail_resp.status_code, 200)
        self.assertContains(detail_resp, "Sudah Dikumpulkan")

    def test_upload_success_triggers_celebration_modal_attribute(self):
        self.client.force_login(self.user)
        resp = self.client.post(
            reverse("upload_resource"),
            data={
                "title": "Tugas Pemrograman Python",
                "course_name": "DDP 1",
                "prodi": "ILKOM",
                "curriculum_year": "Kurikulum 2024",
                "semester": 1,
                "doc_type": "LATIHAN",
                "description": "Latihan rekursi minggu 5",
                "tags": "python, rekursi",
                "file": SimpleUploadedFile("tugas1.pdf", _make_minimal_pdf_bytes(), content_type="application/pdf"),
            },
            follow=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "data-celebrate-message=")
        self.assertContains(resp, "celebration-modal")


FASILKOM_CAS_XML = """<?xml version="1.0" encoding="UTF-8"?>
<cas:serviceResponse xmlns:cas="http://www.yale.edu/tp/cas">
  <cas:authenticationSuccess>
    <cas:user>budi.fasilkom</cas:user>
    <cas:attributes>
      <cas:ldap_cn>Budi Santoso</cas:ldap_cn>
      <cas:kd_org>01.00.12.01</cas:kd_org>
      <cas:peran_user>mahasiswa</cas:peran_user>
      <cas:nama>Budi Santoso</cas:nama>
      <cas:npm>2406123456</cas:npm>
    </cas:attributes>
  </cas:authenticationSuccess>
</cas:serviceResponse>
"""

DOSEN_FASILKOM_CAS_XML = """<?xml version="1.0" encoding="UTF-8"?>
<cas:serviceResponse xmlns:cas="http://www.yale.edu/tp/cas">
  <cas:authenticationSuccess>
    <cas:user>dosen.pacil</cas:user>
    <cas:attributes>
      <cas:kd_org>12.01</cas:kd_org>
      <cas:peran_user>staff</cas:peran_user>
      <cas:nama>Dr. Rina Kusuma</cas:nama>
      <cas:nip>198501012010122001</cas:nip>
    </cas:attributes>
  </cas:authenticationSuccess>
</cas:serviceResponse>
"""

NON_FASILKOM_CAS_XML = """<?xml version="1.0" encoding="UTF-8"?>
<cas:serviceResponse xmlns:cas="http://www.yale.edu/tp/cas">
  <cas:authenticationSuccess>
    <cas:user>andi.teknik</cas:user>
    <cas:attributes>
      <cas:kd_org>01.00.04.01</cas:kd_org>
      <cas:peran_user>mahasiswa</cas:peran_user>
      <cas:nama>Andi Wijaya</cas:nama>
      <cas:npm>2406999999</cas:npm>
    </cas:attributes>
  </cas:authenticationSuccess>
</cas:serviceResponse>
"""

FAILED_CAS_XML = """<?xml version="1.0" encoding="UTF-8"?>
<cas:serviceResponse xmlns:cas="http://www.yale.edu/tp/cas">
  <cas:authenticationFailure code="INVALID_TICKET">
    Ticket ST-invalid not recognized
  </cas:authenticationFailure>
</cas:serviceResponse>
"""


class SSOUIAndThreeTierRBACTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls._temp_media = tempfile.mkdtemp()
        cls._override = override_settings(MEDIA_ROOT=cls._temp_media)
        cls._override.enable()

    @classmethod
    def tearDownClass(cls):
        cls._override.disable()
        shutil.rmtree(cls._temp_media, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.sso_uploader = User.objects.create_user(
            username="sso_uploader.pacil",
            email="uploader.pacil@ui.ac.id",
            first_name="Sari",
            last_name="Fasilkom",
            password="password123",
            is_verified=True,
        )
        UserProfile.objects.create(
            user=self.sso_uploader,
            is_sso_verified=True,
            sso_username="uploader.pacil",
            full_name="Sari Fasilkom",
            npm="2306111111",
            kd_org="02.00.12.01",
        )

        self.google_viewer = User.objects.create_user(
            username="viewer_gmail",
            email="viewer@gmail.com",
            first_name="Riko",
            last_name="Viewer",
            password="password123",
            is_verified=True,
        )

        self.resource = Resource.objects.create(
            title="Catatan DDP 1 Rekursi",
            course_name="DDP 1",
            prodi="ILKOM",
            semester=1,
            doc_type="CATATAN",
            file=SimpleUploadedFile(
                "rekursi.pdf",
                _make_minimal_pdf_bytes(),
                content_type="application/pdf",
            ),
            uploader=self.sso_uploader,
        )

    def _mock_requests_response(self, xml_body: str, status_code: int = 200):
        mock_resp = MagicMock()
        mock_resp.status_code = status_code
        mock_resp.text = xml_body
        mock_resp.raise_for_status.return_value = None
        return mock_resp

    def test_sso_login_stores_next_in_session_and_keeps_clean_https_service_url(self):
        resp = self.client.get(
            reverse("sso_login"),
            {"next": f"/resource/{self.resource.pk}/"},
            HTTP_HOST="testserver",
            HTTP_X_FORWARDED_PROTO="https",
        )
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(
            self.client.session.get("sso_next_url"),
            f"/resource/{self.resource.pk}/",
        )

        parsed_redirect = urlparse(resp["Location"])
        self.assertEqual(parsed_redirect.scheme, "https")
        self.assertEqual(parsed_redirect.netloc, "sso.ui.ac.id")
        self.assertEqual(parsed_redirect.path, "/cas2/login")
        qs = parse_qs(parsed_redirect.query)
        self.assertEqual(
            qs["service"],
            ["https://testserver/accounts/sso/callback/"],
        )

    @override_settings(
        SSO_RELAY_URL="https://script.google.com/macros/s/test-relay/exec",
        SSO_RELAY_SECRET="secret-123",
        SSO_FASILKOM_ONLY=True,
    )
    @patch("hub.views.sso_views.requests.get")
    def test_sso_callback_fasilkom_via_relay_creates_verified_profile_and_logs_in(
        self, mock_get
    ):
        mock_get.return_value = self._mock_requests_response(FASILKOM_CAS_XML)

        session = self.client.session
        session["sso_next_url"] = reverse(
            "resource_detail", kwargs={"pk": self.resource.pk}
        )
        session.save()

        resp = self.client.get(
            reverse("sso_callback"),
            {"ticket": "ST-12345-FASILKOM"},
            HTTP_HOST="testserver",
            HTTP_X_FORWARDED_PROTO="https",
        )
        self.assertRedirects(
            resp,
            reverse("resource_detail", kwargs={"pk": self.resource.pk}),
            fetch_redirect_response=False,
        )

        mock_get.assert_called_once_with(
            "https://script.google.com/macros/s/test-relay/exec",
            params={
                "key": "secret-123",
                "ticket": "ST-12345-FASILKOM",
                "service": "https://testserver/accounts/sso/callback/",
            },
            timeout=15,
            allow_redirects=True,
        )

        user = User.objects.get(username="sso_budi.fasilkom")
        self.assertEqual(user.email, "budi.fasilkom@ui.ac.id")
        self.assertEqual(user.get_full_name(), "Budi Santoso")
        self.assertTrue(user.profile.is_sso_verified)
        self.assertEqual(user.profile.npm, "2406123456")
        self.assertEqual(user.profile.kd_org, "01.00.12.01")
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    @override_settings(SSO_RELAY_URL="", SSO_FASILKOM_ONLY=True)
    @patch("hub.views.sso_views.requests.get")
    def test_sso_callback_dosen_without_npm_uses_nip_and_direct_cas(self, mock_get):
        mock_get.return_value = self._mock_requests_response(DOSEN_FASILKOM_CAS_XML)

        resp = self.client.get(
            reverse("sso_callback"), {"ticket": "ST-DOSEN-1201"}
        )
        self.assertRedirects(resp, "/", fetch_redirect_response=False)

        user = User.objects.get(username="sso_dosen.pacil")
        self.assertTrue(user.profile.is_sso_verified)
        self.assertEqual(user.profile.npm, "198501012010122001")
        self.assertEqual(user.profile.kd_org, "12.01")

    @override_settings(SSO_RELAY_URL="", SSO_FASILKOM_ONLY=True)
    @patch("hub.views.sso_views.requests.get")
    def test_sso_callback_non_fasilkom_rejected_when_fasilkom_only_true(self, mock_get):
        mock_get.return_value = self._mock_requests_response(NON_FASILKOM_CAS_XML)

        resp = self.client.get(
            reverse("sso_callback"),
            {"ticket": "ST-NON-FASILKOM"},
            follow=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(User.objects.filter(username="sso_andi.teknik").exists())
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertContains(
            resp,
            "Akses penuh SSO dikhususkan untuk sivitas Fasilkom UI.",
        )

    @override_settings(SSO_RELAY_URL="")
    @patch("hub.views.sso_views.requests.get")
    def test_sso_callback_invalid_ticket_redirects_to_login_with_error(self, mock_get):
        mock_get.return_value = self._mock_requests_response(FAILED_CAS_XML)

        resp = self.client.get(
            reverse("sso_callback"),
            {"ticket": "ST-INVALID"},
            follow=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertContains(resp, "Validasi tiket SSO UI gagal")

    def test_guest_rbac_can_browse_index_but_redirected_on_protected_routes(self):
        index_resp = self.client.get(reverse("index"), {"q": "Rekursi"})
        self.assertEqual(index_resp.status_code, 200)

        for url in [
            reverse("resource_detail", kwargs={"pk": self.resource.pk}),
            reverse("resource_pdf_preview", kwargs={"pk": self.resource.pk}),
            reverse("resource_pdf_download", kwargs={"pk": self.resource.pk}),
            reverse("upload_resource"),
        ]:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 302)
            self.assertIn(reverse("login"), resp["Location"])

    def test_google_viewer_can_view_detail_and_preview_but_denied_download_upload_review_and_vote(
        self,
    ):
        self.client.force_login(
            self.google_viewer,
            backend="django.contrib.auth.backends.ModelBackend",
        )

        # Boleh membuka detail & pratinjau inline PDF
        detail_resp = self.client.get(
            reverse("resource_detail", kwargs={"pk": self.resource.pk})
        )
        self.assertEqual(detail_resp.status_code, 200)
        self.assertContains(detail_resp, "Masuk dengan SSO UI untuk akses penuh")
        self.assertContains(detail_resp, "Viewer")

        preview_resp = self.client.get(
            reverse("resource_pdf_preview", kwargs={"pk": self.resource.pk})
        )
        self.assertEqual(preview_resp.status_code, 200)
        self.assertEqual(preview_resp["Content-Type"], "application/pdf")
        self.assertIn("inline", preview_resp["Content-Disposition"])
        preview_resp.close()

        # Ditolak (403) saat mencoba download PDF
        download_resp = self.client.get(
            reverse("resource_pdf_download", kwargs={"pk": self.resource.pk})
        )
        self.assertEqual(download_resp.status_code, 403)
        self.assertContains(
            download_resp,
            "Fitur ini khusus sivitas Fasilkom UI terverifikasi.",
            status_code=403,
        )

        # Ditolak (403) saat mencoba akses halaman upload maupun POST upload
        upload_get_resp = self.client.get(reverse("upload_resource"))
        self.assertEqual(upload_get_resp.status_code, 403)

        upload_post_resp = self.client.post(
            reverse("upload_resource"),
            data={"title": "Coba Upload Viewer"},
        )
        self.assertEqual(upload_post_resp.status_code, 403)

        # Ditolak (403) saat mencoba submit ulasan maupun quick_vote
        review_resp = self.client.post(
            reverse("resource_detail", kwargs={"pk": self.resource.pk}),
            data={"rating": 5, "comment": "Bagus!", "is_still_relevant": True},
        )
        self.assertEqual(review_resp.status_code, 403)
        self.assertEqual(Review.objects.count(), 0)

        vote_resp = self.client.post(
            reverse("resource_detail", kwargs={"pk": self.resource.pk}),
            data={"quick_vote": "relevant"},
        )
        self.assertEqual(vote_resp.status_code, 403)
        self.assertEqual(Review.objects.count(), 0)

        # AJAX request menghasilkan JSON 403
        ajax_resp = self.client.post(
            reverse("resource_detail", kwargs={"pk": self.resource.pk}),
            data={"quick_vote": "relevant"},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(ajax_resp.status_code, 403)
        self.assertIn("sso_login_url", ajax_resp.json())

    def test_sso_verified_member_has_full_access_to_download_review_and_vote(self):
        self.client.force_login(
            self.sso_uploader,
            backend="django.contrib.auth.backends.ModelBackend",
        )

        download_resp = self.client.get(
            reverse("resource_pdf_download", kwargs={"pk": self.resource.pk})
        )
        self.assertEqual(download_resp.status_code, 200)
        self.assertIn("attachment", download_resp["Content-Disposition"])
        download_resp.close()

        review_resp = self.client.post(
            reverse("resource_detail", kwargs={"pk": self.resource.pk}),
            data={
                "rating": 5,
                "comment": "Sangat membantu UTS!",
                "is_still_relevant": True,
            },
        )
        self.assertEqual(review_resp.status_code, 302)
        self.assertTrue(
            Review.objects.filter(
                resource=self.resource, user=self.sso_uploader, rating=5
            ).exists()
        )

    def test_allauth_login_page_and_google_oauth_button_remain_functional(self):
        resp = self.client.get("/accounts/login/?next=/upload/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Masuk dengan SSO UI")
        self.assertContains(resp, "Continue with Google")
        self.assertContains(resp, "/accounts/sso/login/?next=%2Fupload%2F")
        self.assertContains(resp, "/accounts/google/login/")

