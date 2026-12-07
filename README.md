# Academic Knowledge Hub (AKH) — Fasilkom UI

**Repositori Materi Akademik Terpusat Berbasis *In-Document TF-IDF Search* & Deteksi Duplikat Otomatis**  
Proyek Kelompok **K15** — Mata Kuliah **Dasar-Dasar Pemrograman 1 (DDP1)**, Fakultas Ilmu Komputer Universitas Indonesia, Semester Gasal 2026–2027.

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=flat-square&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-6.1.3-092E20?style=flat-square&logo=django&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.9.1-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)
![pdfplumber](https://img.shields.io/badge/pdfplumber-0.11.11-2563EB?style=flat-square)
![Google OAuth 2.0](https://img.shields.io/badge/Auth-Google%20OAuth%202.0-4285F4?style=flat-square&logo=google&logoColor=white)
![Live Deployment](https://img.shields.io/badge/Deployment-PythonAnywhere-10B981?style=flat-square)

> **Tautan Penting Proyek**
> - **Live Demo:** [https://akhfasilkom.pythonanywhere.com](https://akhfasilkom.pythonanywhere.com)
> - **Repositori GitHub:** [https://github.com/VedantaDev/DDP-K15](https://github.com/VedantaDev/DDP-K15)
> - **Video Demonstrasi (YouTube):** `[MASUKKAN_LINK_YOUTUBE_DI_SINI]`

---

## 1. Latar Belakang & Permasalahan

Mahasiswa Fakultas Ilmu Komputer Universitas Indonesia (Fasilkom UI) secara berkelanjutan mengandalkan berbagai sumber belajar lintas angkatan—mulai dari catatan kuliah, rangkuman materi, latihan soal, hingga arsip pembahasan ujian—untuk menunjang pemahaman pada mata kuliah berintensitas tinggi. Namun, pengelolaan sumber belajar yang ada saat ini masih menghadapi empat kendala struktural:

1. **Fragmentasi Penyimpanan Tanpa Taksonomi Standar:** Materi belajar tersebar di berbagai folder Google Drive angkatan, tautan pribadi, dan riwayat grup pesan singkat tanpa standar penamaan maupun pengelompokan yang konsisten berdasarkan program studi, semester, dan jenis dokumen.
2. **Keterbatasan Pencarian pada Nama Berkas:** Platform penyimpanan awan umum umumnya hanya mencocokkan kueri terhadap judul berkas. Mahasiswa kesulitan menemukan halaman spesifik yang membahas suatu subtopik teknis (misalnya *"base case rekursi"*, *"rotasi AVL tree"*, atau *"Boyce-Codd Normal Form"*) apabila istilah tersebut hanya tertulis di dalam isi halaman PDF.
3. **Penumpukan Dokumen Duplikat:** Tanpa mekanisme pemeriksaan kemiripan isi saat pengunggahan, dokumen yang identik atau sekadar berganti nama berkas kerap diunggah berulang kali sehingga menurunkan keterbacaan katalog.
4. **Ketiadaan Indikator Relevansi terhadap Kurikulum Terbaru:** Perubahan silabus antar-kurikulum membuat mahasiswa kesulitan membedakan materi arsip yang masih relevan dengan capaian pembelajaran saat ini dari materi yang sudah usang.

---

## 2. Solusi & Keunggulan Unik

**Academic Knowledge Hub (AKH)** adalah aplikasi web berbasis *Model-View-Template* (MVT) yang mengintegrasikan repositori dokumen akademik Fasilkom UI dengan *pipeline* ekstraksi teks PDF per halaman serta mesin *Information Retrieval* berbasis *Term Frequency–Inverse Document Frequency* (TF-IDF) dan *Cosine Similarity*.

Setiap berkas PDF yang diunggah diekstrak secara otomatis halaman demi halaman, divalidasi terhadap seluruh koleksi menggunakan *TF-IDF Duplicate Gatekeeper*, diberi saran *tag* otomatis apabila pengunggah tidak mencantumkan *tag*, serta dapat ditelusuri hingga ke tingkat cuplikan kalimat dan nomor halaman kemunculannya.

| Aspek Fungsional | Arsip Konvensional (Google Drive / Grup Chat / CRUD Standar) | Academic Knowledge Hub (AKH) — Fasilkom UI |
| :--- | :--- | :--- |
| **Cakupan Pencarian** | Terbatas pada nama berkas atau metadata judul | ***In-Document Full-Text Search*** menembus teks di setiap halaman PDF menggunakan *TF-IDF* & *Cosine Similarity* |
| **Navigasi Hasil Cari** | Pengguna harus membuka dan memindai halaman PDF secara manual | Menampilkan **cuplikan kalimat konteks & nomor halaman** (`Hal. X`) yang langsung melompat ke halaman terkait pada *PDF viewer* |
| **Kontrol Duplikasi** | Tidak ada; berkas identik dengan nama berbeda tetap tersimpan | ***Automated Duplicate Gatekeeper*** menolak otomatis unggahan dengan kemiripan `>= 80%` dan memberi peringatan pada rentang `50%–79.9%` |
| **Pelabelan Topik (*Tagging*)** | Bergantung sepenuhnya pada input manual pengunggah | ***Auto-Tagging*** mengekstrak hingga 4 kata kunci paling dominan secara otomatis dari isi PDF apabila kolom *tags* dikosongkan |
| **Validasi Kurikulum** | Tidak tersedia indikator kelayakan isi materi | ***Peer Rating* (`1–5`) & *Curriculum Relevance Voting*** yang menghitung persentase kesesuaian materi terhadap silabus terkini |
| **Alur Autentikasi** | Pengelolaan akun terpisah atau formulir kata sandi manual | ***Single-Click Google OAuth 2.0*** untuk seluruh akun Google (`@gmail.com` maupun `@ui.ac.id`) tanpa kata sandi atau OTP manual |

---

## 3. Fitur Utama

1. **Autentikasi Satu Tombol via Google OAuth 2.0 (`django-allauth`):**
   - Menggunakan alur tombol tunggal **"Continue with Google"** dengan parameter `prompt="select_account"` untuk memilih akun Google secara langsung.
   - Terintegrasi dengan *custom user model* (`hub.User`) melalui `GoogleSocialAccountAdapter` yang secara otomatis mengaktifkan status verifikasi pengguna (`is_verified = True`, `is_active = True`) serta menghubungkan akun secara otomatis berdasarkan kecocokan alamat surel (*case-insensitive*) tanpa memerlukan verifikasi OTP manual.
2. ***In-Document Smart Search* & Cuplikan Nomor Halaman:**
   - Memvektorisasi kueri pengguna bersama korpus gabungan (`title`, `course_name`, `tags`, dan `full_text` hasil ekstraksi PDF) menggunakan `TfidfVectorizer` dengan daftar *stopwords* dwibahasa (Indonesia dan Inggris).
   - Mengurutkan hasil berdasarkan persentase skor relevansi *Cosine Similarity* dan mengekstrak potongan teks konteks sepanjang `-60` hingga `+100` karakter beserta nomor halaman kemunculan kata kunci melalui `find_page_snippet()`.
3. ***Automated Duplicate Detection* & *Auto-Tagging*:**
   - Membandingkan teks PDF baru terhadap arsip yang telah terindeks (`max_features=3000`) dengan tiga ambang batas keputusan pada `check_duplicate()`:
     - **Kemiripan `>= 80.0%` (`duplicate`):** Unggahan ditolak secara otomatis dan menampilkan judul dokumen yang terdeteksi serupa.
     - **Kemiripan `50.0% – 79.9%` (`similar`):** Dokumen tetap disimpan disertai notifikasi peringatan kemiripan.
     - **Kemiripan `< 50.0%` (`ok`):** Dokumen dinyatakan unik dan langsung diindeks.
   - Apabila kolom `tags` dikosongkan dan teks PDF memiliki minimal 30 karakter, `extract_auto_tags()` secara otomatis menghasilkan hingga **4 *tag* kata kunci** dengan bobot TF-IDF tertinggi (`len(term) > 3`).
4. **Kategorisasi Akademik Terstruktur:**
   - Mendukung penyaringan berlapis yang dikombinasikan langsung dengan kueri pencarian berdasarkan **Program Studi** (`Ilmu Komputer`, `Sistem Informasi`, `Kecerdasan Artifisial (AI)`, `Mata Kuliah Wajib Fakultas`), **Semester** (`1` sampai `8`), dan **Jenis Dokumen** (`Catatan Kuliah`, `Rangkuman Materi`, `Latihan Soal`, `Arsip & Pembahasan Ujian`), dilengkapi metadata tahun kurikulum.
5. **Pratinjau PDF Tersemat (*Jump-to-Page*), Deteksi *Scanned PDF*, & Unduhan Langsung:**
   - Menyediakan pratinjau dokumen menggunakan `<iframe>` terintegrasi yang mendukung lompatan otomatis ke nomor halaman hasil pencarian (`#page=X`), tombol buka di tab baru, tombol unduh langsung, serta indikator peringatan otomatis apabila PDF terdeteksi sebagai hasil pindaian gambar (`len(full_text) < 30`).
6. ***Peer Rating* & Validasi Relevansi Silabus:**
   - Pengguna terautentikasi dapat memberikan rating skala `1–5`, komentar ulasan, serta status kesesuaian materi dengan silabus saat ini. Sistem menjaga keunikan satu ulasan per pengguna per materi menggunakan `UniqueConstraint` dan mekanisme `update_or_create()`, lalu mengakumulasi rata-rata skor dan persentase relevansi secara *real-time*.
7. **Antarmuka *Sleek Dark Mode* & Navigasi Cepat:**
   - Mengusung palet warna gelap berfokus keterbacaan (`#09090B` / `#111114`), tipografi `Inter` dan `JetBrains Mono`, *dropzone* unggah PDF interaktif, serta pintasan papan ketik global (`/` atau `Ctrl+K`) untuk memfokuskan bilah pencarian dari halaman mana pun.

---

## 4. Konsep & Teknologi Baru (Eksplorasi di Luar Kelas)

Proyek ini mengimplementasikan sejumlah konsep rekayasa perangkat lunak dan pemrosesan teks di luar cakupan materi dasar perkuliahan DDP1:

| Kategori | Teknologi / Library | Konsep Pemrograman & Rekayasa Baru | Peran dalam AKH |
| :--- | :--- | :--- | :--- |
| **Web Framework & ORM** | `Django==6.1.3` | Arsitektur *Model-View-Template* (MVT), *Object-Relational Mapping* (ORM), *Custom `AbstractUser`*, & *Database Constraints* | Mengelola skema relasional (`User`, `Resource`, `Review`), validasi formulir, proteksi CSRF, dan *routing* modular |
| **Autentikasi Terfederasi** | `django-allauth==65.23.1`, `PyJWT==2.15.1`, `oauthlib==4.0.1` | Protokol *OAuth 2.0*, verifikasi *JSON Web Token* (JWT `id_token`), & pola desain *Adapter* (`DefaultSocialAccountAdapter`) | Menangani *Single Sign-On* Google untuk seluruh domain akun Google dan menyinkronkannya ke model `hub.User` |
| **Pemrosesan Dokumen** | `pdfplumber==0.11.11`, `pdfminer.six==20260107` | Ekstraksi aliran teks per halaman dari struktur biner PDF, normalisasi *Regular Expression*, & manajemen *file stream pointer* (`seek(0)`) | Mengekstrak teks per halaman ke struktur `JSONField` sekaligus mendeteksi dokumen PDF hasil pindaian gambar |
| **NLP & *Information Retrieval*** | `scikit-learn==1.9.1`, `numpy==2.5.5`, `scipy==1.18.1` | *Vector Space Model*, pembobotan *TF-IDF*, perhitungan sudut vektor *Cosine Similarity*, & penyaringan *stopwords* | Meranking relevansi pencarian isi dokumen, mendeteksi ambang duplikasi unggahan, dan mengekstrak *auto-tags* |
| **Konfigurasi & Keamanan** | `python-dotenv==1.2.4` | Pemisahan konfigurasi berbasis *Twelve-Factor App* melalui *environment variables* | Memuat kredensial sensitif dan konfigurasi lintas lingkungan (lokal vs produksi) dari berkas `.env` |
| **Deployment & Aset Statis** | `whitenoise==6.12.0`, PythonAnywhere WSGI | *WSGI Application Serving*, *Static File Manifest*, & konfigurasi *HTTPS Reverse Proxy Header* | Menyajikan aplikasi secara publik beserta aset statis dan berkas media PDF secara persisten |

---

## 5. Arsitektur Sistem & Alur Data

### 5.1 Diagram *Pipeline* Unggah & Pencarian Pintar
Diagram berikut menggambarkan aliran pemrosesan data pada saat pengguna mengunggah dokumen PDF baru maupun saat melakukan pencarian berbasis isi dokumen:

```mermaid
flowchart TD
    subgraph UPLOAD["1. Upload & Indexing Pipeline"]
        U1["Pengguna Terautentikasi (Google OAuth 2.0)"] -->|"POST Form + Berkas .PDF"| V1["upload_resource_view (auth_views.py)"]
        V1 --> P1["extract_pdf_by_page() (pdfplumber)"]
        P1 -->|"Teks per halaman + full_text + is_scanned"| G1["check_duplicate() (TfidfVectorizer + Cosine Similarity)"]
        G1 -->|">= 80.0% (Duplikat)"| R1["Tolak Unggahan & Tampilkan Pesan Error"]
        G1 -->|"50.0% - 79.9% (Mirip)"| W1["Beri Peringatan Kemiripan & Lanjut Simpan"]
        G1 -->|"< 50.0% (Unik)"| T1{"Kolom Tags Kosong?"}
        W1 --> T1
        T1 -->|"Ya (len >= 30 karakter)"| A1["extract_auto_tags() (Top 4 Kata Kunci TF-IDF)"]
        T1 -->|"Tidak"| S1["Simpan Metadata, JSON Halaman, & File PDF"]
        A1 --> S1
        S1 --> DB[("SQLite3 (db.sqlite3) & Folder /media/")]
    end

    subgraph SEARCH["2. Smart Search & Snippet Pipeline"]
        U2["Pengguna / Pengunjung"] -->|"GET kueri q + filter"| V2["index_view (main_views.py)"]
        V2 --> F1["Filter Queryset ORM (Prodi, Semester, Jenis Dokumen)"]
        F1 --> DB
        DB -->|"Kandidat Dokumen"| C1["TfidfVectorizer + cosine_similarity(query, corpus)"]
        C1 --> SN1["Urutkan Skor Relevansi & find_page_snippet()"]
        SN1 --> UI1["Render index.html (Skor TF-IDF % + Cuplikan Hal. X)"]
        UI1 -->|"Klik Materi (?page=X)"| UI2["detail.html (Iframe PDF Viewer Lompat Hal. X)"]
    end
```

### 5.2 Ringkasan Skema Database (`hub/models.py`)
Aplikasi memiliki tiga entitas utama pada basis data relasional (ditambah tabel manajemen sesi/akun sosial bawaan `django-allauth`):

1. **`User` (`hub_user` — mewarisi `AbstractUser`):**
   - Menyimpan identitas pengguna dengan kolom `email` (`unique=True`), `username`, `first_name`, `last_name`, serta penanda status `is_verified` (`BooleanField`).
2. **`Resource` (`hub_resource`):**
   - Berelasi *Many-to-One* (`ForeignKey`) ke `User` melalui kolom `uploader` (`related_name="uploaded_resources"`).
   - Menyimpan atribut akademik (`title`, `description`, `prodi`, `curriculum_year`, `semester`, `course_name`, `doc_type`, `tags`), berkas fisik `file` (`uploads/%Y/%m/`), data indeks teks `extracted_pages` (`JSONField` berisi daftar objek `{"page": int, "text": str}`), `full_text` (`TextField`), `is_scanned_pdf` (`BooleanField`), dan `created_at`.
3. **`Review` (`hub_review`):**
   - Berelasi *Many-to-One* ke `Resource` (`related_name="reviews"`) dan `User`.
   - Menyimpan `rating` (`PositiveSmallIntegerField`, `1–5`), `comment` (`TextField`), `is_still_relevant` (`BooleanField`), dan `created_at`.
   - Dilengkapi batasan `UniqueConstraint(fields=["resource", "user"], name="unique_user_review")` agar setiap pengguna hanya memiliki satu ulasan aktif per dokumen.

### 5.3 Struktur Direktori Proyek
```text
DDP-K15/
├── manage.py                         # Utilitas baris perintah Django
├── requirements.txt                  # Daftar dependensi Python beserta versi ter-pin
├── .env.example                      # Template variabel environment untuk konfigurasi lokal/produksi
├── .gitignore                        # Aturan pengabaian Git (.env, venv/, db.sqlite3, /media/, /staticfiles/)
├── PROJECT_CONTEXT.md                # Dokumentasi konteks teknis internal & handoff pengembang
├── README.md                         # Dokumentasi utama proyek
│
├── akh_project/                      # Paket konfigurasi utama proyek Django
│   ├── settings.py                   # Pengaturan aplikasi, dotenv, WhiteNoise, allauth, static & media
│   ├── urls.py                       # Routing URL tingkat akar (/admin/, /accounts/, dan hub.urls)
│   ├── wsgi.py                       # Konfigurasi antarmuka WSGI untuk server produksi
│   └── asgi.py                       # Konfigurasi antarmuka ASGI
│
└── hub/                              # Aplikasi inti Academic Knowledge Hub
    ├── models.py                     # Skema model database: User, Resource, dan Review
    ├── adapters.py                   # GoogleSocialAccountAdapter (integrasi Google OAuth -> hub.User)
    ├── forms.py                      # Validasi ResourceUploadForm (.pdf) dan ReviewForm
    ├── urls.py                       # Routing endpoint katalog, autentikasi, unggah, dan detail materi
    ├── admin.py                      # Konfigurasi panel administrasi Django
    ├── tests.py                      # Modul pengujian aplikasi
    ├── migrations/                   # Riwayat migrasi skema database aplikasi hub
    │
    ├── services/                     # Lapisan logika bisnis (terpisah dari layer HTTP/View)
    │   ├── pdf_parser.py             # Ekstraksi teks PDF per halaman & deteksi dokumen hasil scan
    │   └── nlp_engine.py             # Kalkulasi TF-IDF, deteksi duplikat, auto-tagging, & pencarian snippet
    │
    ├── views/                        # Pengendali request/response HTTP per domain fitur
    │   ├── main_views.py             # Katalog utama, penyaringan multi-kriteria, & ranking TF-IDF
    │   ├── search_views.py           # Halaman detail materi, agregasi rating, & penyimpanan ulasan
    │   └── auth_views.py             # Halaman masuk Google OAuth, keluar sesi, & alur unggah PDF
    │
    └── templates/                    # Seluruh antarmuka HTML dengan tema Sleek Dark Mode
        ├── hub/
        │   ├── base.html             # Kerangka dasar, konfigurasi Tailwind, navbar, & komponen pesan
        │   ├── index.html            # Halaman katalog, filter sidebar, & hasil pencarian bersnippet
        │   ├── detail.html           # Tampilan terbelah: metadata + pratinjau PDF & panel ulasan silabus
        │   ├── upload.html           # Formulir unggah dokumen, dropzone PDF, & informasi ambang TF-IDF
        │   └── auth.html             # Kartu autentikasi terpusat satu tombol "Continue with Google"
        ├── account/
        │   └── login.html            # Penyesuaian tampilan rute /accounts/login/ bawaan allauth
        └── socialaccount/
            ├── login_cancelled.html  # Halaman saat proses masuk Google dibatalkan pengguna
            └── authentication_error.html # Halaman saat terjadi kendala autentikasi OAuth
```

---

## 6. Pratinjau Antarmuka (*Screenshots*)

> *Catatan: Berkas tangkapan layar ditempatkan pada direktori `docs/screenshots/`.*

| Beranda & Filter Katalog | Pencarian Isi PDF (*TF-IDF* & *Page Snippet*) |
| :---: | :---: |
| ![Beranda AKH](docs/screenshots/beranda.png) | ![Pencarian Pintar TF-IDF](docs/screenshots/pencarian.png) |
| *Katalog materi dengan filter Program Studi, Semester 1–8, dan Jenis Dokumen* | *Peringkat relevansi Cosine Similarity beserta cuplikan nomor halaman PDF* |

| Unggah Materi & *TF-IDF Gatekeeper* | Detail Materi, Pratinjau PDF, & Ulasan Silabus |
| :---: | :---: |
| ![Halaman Unggah PDF](docs/screenshots/upload.png) | ![Detail Materi & Pratinjau PDF](docs/screenshots/detail-pdf.png) |
| *Formulir metadata dengan dropzone PDF dan indikator ambang batas duplikat* | *Pratinjau dokumen tersemat (jump-to-page) bersama rating & validasi kurikulum* |

---

## 7. Panduan Instalasi & Menjalankan Secara Lokal

### 7.1 Prasyarat
- **Python 3.12** atau **Python 3.13** (dikembangkan dan diuji pada `Python 3.13`).
- **Git** terpasang pada sistem.
- Kredensial **OAuth 2.0 Client ID** (tipe *Web application*) dari [Google Cloud Console](https://console.cloud.google.com/apis/credentials) untuk menguji fitur masuk dengan Google secara lokal.

### 7.2 Langkah Instalasi
1. **Clone repositori proyek:**
   ```bash
   git clone https://github.com/VedantaDev/DDP-K15.git
   cd DDP-K15
   ```

2. **Buat dan aktifkan *virtual environment*:**
   - **Windows (PowerShell):**
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   - **Windows (Git Bash):**
     ```bash
     python -m venv venv
     source venv/Scripts/activate
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Pasang seluruh dependensi:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Konfigurasi berkas `.env`:**
   Salin templat `.env.example` menjadi berkas `.env` di direktori akar proyek:
   - **Windows (PowerShell):** `Copy-Item .env.example .env`
   - **Git Bash / macOS / Linux:** `cp .env.example .env`

   Sesuaikan nilai variabel di dalam `.env` mengacu pada tabel berikut:

   | Nama Variabel | Contoh Nilai Lokal (`.env.example`) | Keterangan |
   | :--- | :--- | :--- |
   | `DEBUG` | `True` | Aktifkan mode *debug* (`True`) hanya untuk pengembangan lokal; ubah ke `False` di produksi |
   | `SECRET_KEY` | `ganti-dengan-secret-key-acak-yang-panjang-dan-aman` | Kunci kriptografi sesi dan token CSRF Django |
   | `ALLOWED_HOSTS` | `localhost,127.0.0.1` | Daftar *host* yang diizinkan mengakses server Django (dipisahkan koma) |
   | `CSRF_TRUSTED_ORIGINS` | `http://localhost:8000,http://127.0.0.1:8000` | Daftar *origin* terpercaya termasuk skema `http://` atau `https://` |
   | `GOOGLE_CLIENT_ID` | `your-google-client-id.apps.googleusercontent.com` | *Client ID* OAuth 2.0 dari Google Cloud Console |
   | `GOOGLE_CLIENT_SECRET` | `your-google-client-secret` | *Client Secret* OAuth 2.0 dari Google Cloud Console |

   > **Konfigurasi Google Cloud Console (Lokal):** Pastikan URI berikut telah didaftarkan pada bagian **Authorized redirect URIs** di kredensial OAuth 2.0 Anda:
   > `http://127.0.0.1:8000/accounts/google/login/callback/`

5. **Jalankan migrasi database dan pemeriksaan sistem:**
   ```bash
   python manage.py migrate
   python manage.py check
   ```

6. **Jalankan server pengembangan lokal:**
   ```bash
   python manage.py runserver
   ```
   Buka peramban dan akses aplikasi pada alamat: **[http://127.0.0.1:8000](http://127.0.0.1:8000)**.

---

## 8. Ringkasan Deployment Produksi

Aplikasi dideploy secara publik menggunakan layanan PaaS **PythonAnywhere** pada alamat **[https://akhfasilkom.pythonanywhere.com](https://akhfasilkom.pythonanywhere.com)** dengan arsitektur konfigurasi sebagai berikut:

- **Antarmuka WSGI & Manajemen Konfigurasi:** Server PythonAnywhere menjalankan aplikasi melalui titik masuk `akh_project.wsgi:application`. Variabel sensitif (`SECRET_KEY`, `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`) serta pengaturan domain produksi dimuat dari berkas `.env` di server menggunakan `python-dotenv` tanpa kredensial *hardcoded* di dalam repositori.
- **Penyimpanan Data & Media Persisten:** Basis data relasional menggunakan berkas `db.sqlite3` pada penyimpanan persisten server, sedangkan seluruh dokumen PDF yang diunggah pengguna disimpan di direktori `MEDIA_ROOT` (`BASE_DIR / "media"`) dan dipetakan pada rute `/media/`.
- **Penyajian Aset Statis:** Seluruh aset statis dikumpulkan ke `STATIC_ROOT` (`BASE_DIR / "staticfiles"`) melalui perintah `python manage.py collectstatic --noinput` dan dilayani secara efisien melalui kombinasi pemetaan direktori statis PythonAnywhere serta `WhiteNoiseMiddleware`.
- **Keamanan Produksi & *Reverse Proxy* HTTPS:** Pada lingkungan produksi (`DEBUG=False`), aplikasi mengaktifkan validasi `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS=https://akhfasilkom.pythonanywhere.com`, `SESSION_COOKIE_SECURE=True`, `CSRF_COOKIE_SECURE=True`, serta `SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")` agar *callback* Google OAuth 2.0 selalu dibentuk menggunakan protokol `https://`.

---

## 9. Tim Pengembang (Kelompok K15) & Pembagian Kontribusi

Proyek ini dikembangkan secara kolaboratif oleh **Kelompok K15 — DDP1 Fasilkom UI Semester Gasal 2026–2027**:

| Nama Lengkap | NPM | Username GitHub | Peran / Area Kontribusi |
| :--- | :--- | :--- | :--- |
| **Vedanta Sanggradinata** | `[NPM_VEDANTA]` | [@VedantaDev](https://github.com/VedantaDev) | `[Peran: misal Arsitektur Backend, OAuth 2.0, UI Dark Mode & Deployment]` |
| **Fandhika Baruna** | `[NPM_BARUNA]` | `@[GITHUB_BARUNA]` | `[Peran/Modul yang dikerjakan]` |
| **Jessica [Nama Belakang]** | `[NPM_JESSICA]` | `@[GITHUB_JESSICA]` | `[Peran/Modul yang dikerjakan]` |

---

*Disusun untuk pemenuhan Tugas Proyek Kelompok Dasar-Dasar Pemrograman 1 — Fakultas Ilmu Komputer Universitas Indonesia.*
