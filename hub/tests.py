import shutil
import tempfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .forms import ResourceUploadForm
from .models import Resource, User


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

