# TemanPacil

**Platform Berbagi Materi Belajar Fasilkom UI**
Proyek Kelompok 15 — Dasar-Dasar Pemrograman 1, Semester Gasal 2026/2027, Fakultas Ilmu Komputer Universitas Indonesia.

- **Demo Live:** https://temanpacil.pythonanywhere.com
- **Repositori:** https://github.com/VedantaDev/DDP-K15
- **Video Demonstrasi:** [Tautan Video YouTube]

---

## Latar Belakang & Solusi

Catatan kuliah, rangkuman, dan bank soal Fasilkom UI umumnya tersebar di grup chat dan folder drive tanpa struktur. Pencarian di sana hanya mencocokkan nama berkas, sehingga topik yang hanya tertulis di dalam isi PDF sulit ditemukan. Berkas yang sama juga sering diunggah berulang kali.

TemanPacil menyatukan materi tersebut dalam satu katalog terstruktur (program studi, semester, jenis dokumen):

- Teks setiap PDF diekstrak per halaman, lalu dicari dengan TF-IDF sehingga hasil menampilkan cuplikan dan nomor halaman.
- Unggahan yang isinya terlalu mirip dengan materi yang sudah ada ditolak atau diberi peringatan.
- Fitur kontribusi (unggah, ulasan, bookmark, wishlist) dikunci khusus sivitas Fasilkom UI yang terverifikasi lewat SSO UI.

## Fitur Utama

- **Pencarian isi PDF (TF-IDF) & deteksi duplikasi:** teks diekstrak dengan `pdfplumber`; kueri dan korpus divektorkan dengan `scikit-learn` (`TfidfVectorizer` + cosine similarity). Unggahan dengan kemiripan ≥ 80% ditolak, 50%–79,9% diberi peringatan. Tag otomatis dibuat bila kolom tag kosong.
- **Autentikasi & RBAC 3 lapis:**
  - *Tamu* — dapat menjelajah katalog.
  - *Google Viewer* — masuk lewat Google OAuth (`django-allauth`), akses baca.
  - *Sivitas Fasilkom UI Terverifikasi* — masuk lewat SSO UI (CAS 2.0 melalui relay Google Apps Script), dapat mengunggah dan berkontribusi (decorator `sso_verified_required`; pengguna Google yang belum terverifikasi menerima respons `403`).
- **Antarmuka dwibahasa (`ID | EN`), Mode Terang/Gelap, dan efek suara ringan** yang dapat dimatikan.
- **Daftar Belajar (Bookmark) & Halaman Profil Kontributor.**
- **Top Kontributor** (leaderboard sivitas Fasilkom terverifikasi) dan **Wishlist Materi** (`MaterialRequest`).
- **Panduan interaktif pengunjung pertama (onboarding tour)** bersama maskot burung hantu, serta halaman error kustom `403` dan `404`.

## Tech Stack & Konsep yang Diterapkan

| Komponen | Teknologi |
| :--- | :--- |
| Bahasa & framework | Python, Django (MVT, ORM, custom `AbstractUser`) |
| Basis data | SQLite |
| Antarmuka | Django Templates, Tailwind CSS, JavaScript |
| Autentikasi | `django-allauth` (Google OAuth 2.0), SSO UI CAS 2.0 via relay |
| Pemrosesan teks | `pdfplumber`, `scikit-learn` |
| Deployment | WhiteNoise, PythonAnywhere |

Konsep di luar materi dasar kelas: arsitektur Django MVT dan ORM, TF-IDF dengan cosine similarity, ekstraksi teks PDF per halaman, protokol CAS 2.0 melalui relay, OAuth 2.0, RBAC, serta konfigurasi berbasis environment variable.

## Struktur Direktori

```text
DDP-K15/
├── manage.py
├── requirements.txt
├── .env.example            # Contoh environment variable
├── akh_project/            # Konfigurasi proyek Django (settings, urls, wsgi/asgi)
└── hub/                    # Aplikasi utama
    ├── models.py           # User, UserProfile, Resource, Bookmark, Review, MaterialRequest
    ├── permissions.py      # Decorator RBAC
    ├── adapters.py         # Adapter Google OAuth
    ├── translations.py     # Teks ID | EN
    ├── services/           # pdf_parser, nlp_engine, email_otp
    ├── views/              # main, auth, search, profile, sso
    ├── templates/          # Halaman HTML (termasuk 403/404)
    ├── static/hub/         # CSS, JS (tema, suara, onboarding), audio, gambar
    ├── migrations/
    └── tests.py
```

## Panduan Instalasi Lokal & Pengujian

Prasyarat: Python 3.12+ dan Git.

```bash
git clone https://github.com/VedantaDev/DDP-K15.git
cd DDP-K15

# Buat & aktifkan virtual environment
python -m venv venv
# Windows (PowerShell): .\venv\Scripts\Activate.ps1
# macOS / Linux       : source venv/bin/activate

pip install -r requirements.txt

# Salin konfigurasi contoh
# Windows (PowerShell): Copy-Item .env.example .env
# macOS / Linux       : cp .env.example .env

python manage.py migrate
python manage.py runserver
```

Aplikasi berjalan di http://127.0.0.1:8000. Untuk menjalankan pengujian:

```bash
python manage.py test
```

Variabel di `.env` (lihat `.env.example`): `DEBUG`, `SECRET_KEY`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `SSO_RELAY_URL`, `SSO_RELAY_SECRET`, `SSO_FASILKOM_ONLY`. Login Google memerlukan redirect URI `http://127.0.0.1:8000/accounts/google/login/callback/` pada Google Cloud Console; login SSO UI memerlukan relay yang dikonfigurasi.

## Anggota Kelompok 15

| Nama | NPM |
| :--- | :--- |
| Vedanta Sanggradinata | `2606888566` |
| Jessica Kirana Lukman | `2606748446` |
| Baruna Fandhika Putra Aulia | `2606887550` |
