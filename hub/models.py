from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


class User(AbstractUser):
    email = models.EmailField(unique=True)
    is_verified = models.BooleanField(default=False)
    otp_code = models.CharField(max_length=6, blank=True, null=True)
    otp_expires_at = models.DateTimeField(blank=True, null=True)

    def is_otp_valid(self, code: str) -> bool:
        if not self.otp_code or not self.otp_expires_at:
            return False
        return self.otp_code == code and timezone.now() <= self.otp_expires_at


class Resource(models.Model):
    PRODI_CHOICES = [
        ("ILKOM", "Ilmu Komputer"),
        ("SI", "Sistem Informasi"),
        ("AI", "Kecerdasan Artifisial (AI)"),
        ("UMUM", "Mata Kuliah Wajib Fakultas"),
    ]
    DOC_TYPE_CHOICES = [
        ("CATATAN", "Catatan Kuliah"),
        ("RANGKUMAN", "Rangkuman Materi"),
        ("LATIHAN", "Latihan Soal"),
        ("UJIAN", "Arsip & Pembahasan Ujian"),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    prodi = models.CharField(max_length=10, choices=PRODI_CHOICES)
    curriculum_year = models.CharField(max_length=20, default="Kurikulum 2024")
    semester = models.PositiveSmallIntegerField()
    course_name = models.CharField(max_length=100)
    doc_type = models.CharField(max_length=15, choices=DOC_TYPE_CHOICES)
    tags = models.CharField(max_length=255, blank=True)

    file = models.FileField(upload_to="uploads/%Y/%m/")
    extracted_pages = models.JSONField(default=list, blank=True)
    full_text = models.TextField(blank=True)
    is_scanned_pdf = models.BooleanField(default=False)

    uploader = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="uploaded_resources"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.course_name}] {self.title}"


class Review(models.Model):
    resource = models.ForeignKey(
        Resource, on_delete=models.CASCADE, related_name="reviews"
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(default=5)
    comment = models.TextField(blank=True)
    is_still_relevant = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["resource", "user"], name="unique_user_review"
            )
        ]