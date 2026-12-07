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
