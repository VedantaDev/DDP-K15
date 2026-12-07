from django import forms
from .models import User, Resource, Review
from .services.email_otp import is_valid_ui_email


class RegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={"class": "form-control"}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={"class": "form-control"}))

    class Meta:
        model = User
        fields = ["username", "email"]
        widgets = {
            "username": forms.TextInput(attrs={"class": "form-control", "placeholder": "Contoh: vedanta.dev"}),
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "nama@ui.ac.id"}),
        }

    def clean_email(self):
        email = self.cleaned_data.get("email", "").strip().lower()
        if not is_valid_ui_email(email):
            raise forms.ValidationError("Gunakan email resmi UI berakhiran @ui.ac.id.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get("password") != cleaned_data.get("confirm_password"):
            raise forms.ValidationError("Konfirmasi password tidak cocok.")
        return cleaned_data


class OTPVerifyForm(forms.Form):
    otp_code = forms.CharField(
        max_length=6,
        min_length=6,
        widget=forms.TextInput(attrs={"class": "form-control text-center fs-4", "placeholder": "123456"}),
    )


class ResourceUploadForm(forms.ModelForm):
    class Meta:
        model = Resource
        fields = [
            "title", "course_name", "prodi", "curriculum_year",
            "semester", "doc_type", "description", "tags", "file",
        ]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "Contoh: Rangkuman Rekursi & List DDP1"}),
            "course_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Contoh: Dasar-Dasar Pemrograman 1"}),
            "prodi": forms.Select(attrs={"class": "form-select"}),
            "curriculum_year": forms.TextInput(attrs={"class": "form-control"}),
            "semester": forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 8}),
            "doc_type": forms.Select(attrs={"class": "form-select"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "tags": forms.TextInput(attrs={"class": "form-control", "placeholder": "Kosongkan untuk auto-tag dari isi PDF"}),
            "file": forms.FileInput(attrs={"class": "form-control", "accept": ".pdf"}),
        }

    def clean_file(self):
        uploaded_file = self.cleaned_data.get("file")
        if uploaded_file and not uploaded_file.name.lower().endswith(".pdf"):
            raise forms.ValidationError("Hanya file berformat .pdf yang diperbolehkan.")
        return uploaded_file


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["rating", "is_still_relevant", "comment"]
        widgets = {
            "rating": forms.Select(
                choices=[(i, f"{i} Bintang") for i in range(5, 0, -1)],
                attrs={"class": "form-select"},
            ),
            "is_still_relevant": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "comment": forms.Textarea(attrs={"class": "form-control", "rows": 2, "placeholder": "Tulis catatan relevansi materi..."}),
        }