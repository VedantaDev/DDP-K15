# PROJECT_CONTEXT.md — Academic Knowledge Hub (AKH) Fasilkom UI

> **Dokumen Handoff Resmi (Tim K15 / DDP-K15 & AI Coding Agents)**
> File ini merangkum konsep produk, arsitektur kode, alur fitur, standar desain UI/UX, keputusan teknis penting, aturan keamanan/deployment, serta daftar pekerjaan lanjutan. **Setiap anggota tim maupun Agent AI wajib membaca dokumen ini sebelum mengubah kode.**
>
> **PERINGATAN REPOSITORI PUBLIK:** Repositori GitHub proyek ini bersifat **publik**. Jangan pernah menuliskan kredensial asli (`SECRET_KEY`, `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, atau isi `.env`) di kode maupun dokumentasi.

---

## 1. Ringkasan Konsep & Tujuan Aplikasi AKH

**Academic Knowledge Hub (AKH) Fasilkom UI** adalah platform repositori materi belajar terpusat untuk mahasiswa **Fakultas Ilmu Komputer Universitas Indonesia (Fasilkom UI)** yang dikembangkan oleh **Kelompok 15 (DDP-K15)**.

### Masalah yang Diselesaikan
Materi kuliah mahasiswa (catatan kuliah, rangkuman, latihan soal, dan pembahasan ujian) sering tersebar di berbagai grup chat atau drive pribadi sehingga sulit dicari isinya, rawan terduplikasi, dan tidak diketahui apakah masih sesuai dengan kurikulum terbaru.

### Tujuan & Nilai Utama Aplikasi
1. **Pencarian Isi Dokumen Pintar (Full-Text PDF Search):** Mahasiswa dapat mencari konsep spesifik (misalnya *"rekursi"*, *"AVL tree"*, *"BCNF"*, *"peta Karnaugh"*) yang berada **di dalam halaman PDF**, diurutkan berdasarkan skor relevansi **TF-IDF Cosine Similarity** lengkap dengan cuplikan kalimat dan nomor halaman kemunculannya.
2. **Penjaga Kualitas Arsip (TF-IDF Duplicate Gatekeeper & Auto-Tag):** Mencegah unggahan PDF duplikat secara otomatis saat proses upload serta menghasilkan tag topik otomatis dari isi dokumen apabila pengunggah mengosongkan kolom tag.
3. **Validasi Komunitas & Relevansi Silabus:** Mahasiswa dapat memberi rating bintang (`1–5`) sekaligus memvalidasi apakah suatu materi masih relevan dengan silabus mata kuliah saat ini.
4. **Akses Mudah Satu Klik (Google OAuth 2.0):** Login dan registrasi dilebur menjadi satu tombol **"Continue with Google"** yang mendukung semua akun Google (`@gmail.com` maupun `@ui.ac.id`) tanpa form password atau OTP manual.

---

## 2. Tech Stack & Arsitektur Folder/File Penting

### 2.1 Tech Stack
| Lapisan | Teknologi / Library | Peran Utama |
| :--- | :--- | :--- |
| **Backend Framework** | `Django==6.1.3` (Python 3.x) | Arsitektur MVT, ORM, routing, session, CSRF, messages |
| **Database** | `SQLite3` (`db.sqlite3`) | Penyimpanan relasional ringan (kompatibel lokal & PythonAnywhere) |
| **Authentication** | `django-allauth==65.23.1` (`PyJWT`, `oauthlib`) | Autentikasi sosial Google OAuth 2.0 (`SOCIALACCOUNT_ONLY`) |
| **Environment Config** | `python-dotenv==1.2.4` | Pemuatan variabel lingkungan dari file `.env` |
| **PDF Processing** | `pdfplumber==0.11.11` | Ekstraksi teks PDF halaman demi halaman & deteksi PDF hasil scan |
| **NLP & IR Engine** | `scikit-learn==1.9.1` (`TfidfVectorizer`, `cosine_similarity`) | Ranking pencarian teks, deteksi kemiripan/duplikat, & ekstraksi auto-tag |
| **Static Serving** | `whitenoise==6.12.0` | Penyajian file statis efisien untuk deployment produksi |
| **Frontend & UI** | Django Templates + Tailwind CSS CDN + Custom CSS | Antarmuka **Sleek Dark Mode** ala Linear/Vercel (`Inter` + `JetBrains Mono`) |

### 2.2 Struktur Direktori & Fungsi File Utama
```text
DDP-K15/
├── manage.py                         # Entry point CLI Django (runserver, migrate, check, collectstatic)
├── requirements.txt                  # Daftar seluruh dependensi Python beserta versi ter-pin
├── .env.example                      # Dokumentasi template variabel environment (aman di-commit)
├── .env                              # Kredensial lokal/produksi (WAJIB ter-ignore oleh Git)
├── .gitignore                        # Aturan pengabaian Git (.env, venv/, db.sqlite3, /media/, /staticfiles/)
├── PROJECT_CONTEXT.md                # Dokumen konteks & handoff tim + AI Agent (file ini)
│
├── akh_project/                      # Konfigurasi inti proyek Django
│   ├── settings.py                   # Konfigurasi env, app, middleware, WhiteNoise, allauth, static & media
│   ├── urls.py                       # Root URL router (/admin/, /accounts/ allauth, "" hub.urls, media dev)
│   ├── wsgi.py                       # Entry point WSGI untuk deployment PythonAnywhere
│   └── asgi.py                       # Entry point ASGI standar Django
│
└── hub/                              # Aplikasi utama Academic Knowledge Hub
    ├── models.py                     # Definisi model database: User (custom), Resource, Review
    ├── adapters.py                   # GoogleSocialAccountAdapter (sinkronisasi OAuth Google -> hub.User)
    ├── forms.py                      # ResourceUploadForm & ReviewForm (+ form legacy auth)
    ├── urls.py                       # Routing fitur utama (/, /upload/, /resource/<pk>/, /login/, /logout/)
    ├── admin.py                      # Registrasi model User, Resource, dan Review ke Django Admin
    ├── tests.py                      # Tempat pengujian otomatis (unit/integration tests)
    │
    ├── services/                     # Service layer (logika bisnis terpisah dari views)
    │   ├── pdf_parser.py             # extract_pdf_by_page(): baca teks per halaman & deteksi PDF scan
    │   ├── nlp_engine.py             # check_duplicate(), extract_auto_tags(), find_page_snippet(), stopwords
    │   └── email_otp.py              # [Legacy] Modul OTP @ui.ac.id lama (tidak dipakai di alur Google OAuth)
    │
    ├── views/                        # Controller/View layer terpecah berdasarkan domain
    │   ├── main_views.py             # index_view: filter katalog + pencarian & perankingan TF-IDF
    │   ├── search_views.py           # resource_detail_view: detail materi, agregasi rating, simpan ulasan
    │   └── auth_views.py             # login_view, logout_view, redirect legacy, & upload_resource_view
    │
    └── templates/                    # Seluruh template HTML bertema Sleek Dark Mode
        ├── hub/
        │   ├── base.html             # Layout induk, font, Tailwind config, navbar kaca, alert, CSS form
        │   ├── index.html            # Halaman utama: sidebar filter sticky, search bar, list hasil + snippet
        │   ├── detail.html           # Split view: metadata + iframe PDF viewer (kiri) & ulasan silabus (kanan)
        │   ├── upload.html           # Form upload PDF + dropzone interaktif + indikator TF-IDF Gatekeeper
        │   └── auth.html             # Kartu login terpusat dengan tombol tunggal "Continue with Google"
        ├── account/
        │   └── login.html            # Override rute /accounts/login/ milik allauth (include hub/auth.html)
        └── socialaccount/
            ├── login_cancelled.html  # Override dark mode saat pengguna membatalkan layar izin Google
            └── authentication_error.html # Override dark mode saat terjadi kegagalan konfigurasi/token OAuth
```

### 2.3 Ringkasan Skema Database (`hub/models.py`)
- **`User(AbstractUser)`** (`AUTH_USER_MODEL = "hub.User"`):
  - `email` (`EmailField(unique=True)`), `is_verified` (`BooleanField`), serta field legacy `otp_code` & `otp_expires_at`.
- **`Resource`**:
  - Metadata akademik: `title`, `description`, `prodi` (`ILKOM` | `SI` | `AI` | `UMUM`), `curriculum_year` (default `"Kurikulum 2024"`), `semester` (`1–8`), `course_name`, `doc_type` (`CATATAN` | `RANGKUMAN` | `LATIHAN` | `UJIAN`), `tags` (string dipisah koma).
  - File & indeks teks: `file` (`uploads/%Y/%m/`), `extracted_pages` (`JSONField` berisi list `{"page": int, "text": str}`), `full_text` (`TextField`), `is_scanned_pdf` (`BooleanField`).
  - Relasi & waktu: `uploader` (`ForeignKey` ke `hub.User`), `created_at`.
- **`Review`**:
  - `resource` (`ForeignKey`), `user` (`ForeignKey`), `rating` (`1–5`), `comment`, `is_still_relevant` (`BooleanField`), `created_at`.
  - Memiliki constraint unik `unique_user_review` (`fields=["resource", "user"]`) sehingga satu pengguna hanya memiliki satu ulasan per dokumen.

---

## 3. Daftar Fitur yang Sudah Selesai & Alur Kerjanya

### 3.1 Autentikasi Satu Tombol "Continue with Google" (Google OAuth 2.0)
1. Pengguna menekan tombol **"Continue with Google"** di navbar (`base.html`), halaman `/login/` (`auth.html`), atau kartu ulasan pada `detail.html`.
2. Permintaan diarahkan ke `{% provider_login_url 'google' %}` (`/accounts/google/login/`) dengan parameter `prompt="select_account"` agar Google Account Chooser selalu muncul (mendukung `@gmail.com` maupun `@ui.ac.id`). Parameter `?next=` otomatis dipertahankan.
3. Setelah callback `/accounts/google/login/callback/`, `GoogleSocialAccountAdapter` (`hub/adapters.py`) memproses akun:
   - Mengisi `email`, `first_name`, `last_name`, dan menghasilkan `username` unik dari prefiks email jika belum ada.
   - Menetapkan `user.is_active = True`, `user.is_verified = True`, dan `user.otp_code = None` secara otomatis tanpa OTP.
   - Jika sudah ada record `hub.User` dengan email yang sama (`email__iexact`), akun Google otomatis dihubungkan (`sociallogin.connect`) dan status `is_verified` diperbarui menjadi `True`.
4. Rute lama `/register/` dan `/verify-otp/` tetap dipertahankan di `hub/urls.py` namun langsung melakukan redirect aman ke `/login/` agar tidak ada broken link.

### 3.2 Upload Materi & Ekstraksi PDF Per Halaman
1. Rute `/upload/` (`upload_resource_view` di `hub/views/auth_views.py`) dilindungi oleh `@login_required(login_url="login")`.
2. `ResourceUploadForm` memvalidasi metadata mata kuliah dan memastikan file berformat `.pdf`.
3. `extract_pdf_by_page(uploaded_file)` di `hub/services/pdf_parser.py` membuka PDF memakai `pdfplumber`, membersihkan spasi berlebih per halaman, menyimpan daftar `{"page": nomor, "text": isi}`, menyusun `full_text`, mengembalikan pointer file ke awal (`file_obj.seek(0)`), dan menandai `is_scanned_pdf = True` apabila total teks hasil ekstraksi kurang dari 30 karakter.

### 3.3 TF-IDF Duplicate Gatekeeper & Auto-Tagging
Sebelum dokumen disimpan ke database, `upload_resource_view` menjalankan `check_duplicate(parsed["full_text"], Resource.objects.all())` di `hub/services/nlp_engine.py`:
- **Kemiripan `>= 80.0%` (`status == "duplicate"`):** Upload **ditolak**, menampilkan alert merah beserta judul materi yang terdeteksi serupa, dan file tidak disimpan.
- **Kemiripan `50.0% – 79.9%` (`status == "similar"`):** Menampilkan banner peringatan kuning bahwa terdapat materi serupa, namun dokumen **tetap disimpan**.
- **Kemiripan `< 50.0%` (`status == "ok"`):** Dokumen lolos penuh.
- **Auto-Tagging:** Apabila pengunggah mengosongkan field `tags` dan PDF memiliki teks (`full_text`), `extract_auto_tags()` mengekstrak hingga 4 kata kunci paling representatif berdasarkan bobot TF-IDF tertinggi (mengabaikan `CUSTOM_STOPWORDS` bahasa Indonesia & Inggris).

### 3.4 Pencarian Pintar TF-IDF, Filter Multi-Kriteria, & Cuplikan Halaman
1. Pada `index_view` (`hub/views/main_views.py`), queryset difilter terlebih dahulu berdasarkan parameter GET `prodi`, `semester` (`1–8`), dan `doc_type`.
2. Jika terdapat kata kunci `q`:
   - Sistem membentuk korpus `[query] + [f"{r.title} {r.course_name} {r.tags} {r.full_text}" for r in results]`.
   - Menghitung skor kemiripan dengan `TfidfVectorizer(stop_words=CUSTOM_STOPWORDS)` + `cosine_similarity`.
   - Menyaring dokumen relevan, menghitung persentase `res.relevance_score`, dan mengurutkan dari skor tertinggi.
   - Memanggil `find_page_snippet(res.extracted_pages, query)` untuk menampilkan nomor halaman (`Hal. X`) beserta potongan kalimat tempat kata kunci ditemukan.

### 3.5 Pratinjau PDF Tersemat (Jump-to-Page) & Unduh Dokumen
- Halaman `/resource/<pk>/` (`detail.html`) menampilkan seluruh metadata materi, tombol **Download PDF** langsung, badge peringatan kuning jika PDF merupakan hasil scan gambar (`is_scanned_pdf`), serta pratinjau dokumen menggunakan `<iframe>`.
- Jika pengguna masuk dari hasil pencarian yang memiliki cuplikan halaman (`?page=X`), URL iframe otomatis ditambahkan `#page=X` dan tersedia tombol **"Lompat ke Hal. X (Hasil Pencarian)"**.

### 3.6 Rating Bintang & Validasi Relevansi Silabus
- Pengguna yang sudah login dapat memilih rating `1–5`, mencentang status *"Materi masih relevan dengan silabus saat ini"*, dan menulis ulasan pada `detail.html`.
- `resource_detail_view` (`hub/views/search_views.py`) menggunakan `Review.objects.update_or_create(...)` sehingga ulasan lama dari pengguna yang sama otomatis diperbarui tanpa duplikasi.
- Panel kanan menampilkan rata-rata skor (`avg_rating / 5.0`), jumlah ulasan, dan progress bar persentase relevansi silabus (`relevance_pct%`).

---

## 4. Standar Desain UI/UX yang Dipakai

Seluruh antarmuka wajib mematuhi gaya **Sleek Dark Mode ala Linear / Vercel** (berdasarkan referensi desain proyek):

1. **Palet Warna Gelap Presisi (Tanpa Gradien Neon):**
   - Background utama (`obsidian`): `#09090B`
   - Card / panel (`surface`): `#111114`
   - Hover / elemen aktif (`elevated`): `#18181B`
   - Teks utama (`ink`): `#F4F4F5` | Teks sekunder (`subink`): `#A1A1AA` | Teks redup (`mutedink`): `#71717A`
   - Identitas brand Fasilkom UI pada logo bar vertikal: Biru `#2563EB` & Merah `#DC2626`
   - Warna status semantik (background opasitas tipis `10%` + border tipis `25%–30%`):
     - Sukses / Relevan / Skor TF-IDF: Emerald (`text-emerald-400`, `bg-emerald-500/10`, `border-emerald-500/25`)
     - Peringatan / PDF Scan / Kemiripan Sedang: Amber (`text-amber-300`/`400`, `bg-amber-500/10`, `border-amber-500/30`)
     - Error / Duplikat / Kurang Relevan: Red (`text-red-300`/`400`, `bg-red-500/10`, `border-red-500/30`)
     - Aksen Fokus & Snippet Halaman: Blue (`text-blue-400`, `border-blue-500/60`)
2. **Border & Permukaan:**
   - Gunakan border tipis `1px` (`border-white/[0.08]` hingga `border-white/[0.12]`), sudut membulat proporsional (`rounded-md`, `rounded-lg`, `rounded-xl`).
   - Efek *glassmorphism* (`backdrop-filter: blur(12px)`) **hanya** digunakan pada sticky navbar atas (`.glass-bar`), tidak diumbar ke seluruh kartu.
   - **Dilarang keras** menambahkan gradien neon ungu/sian, efek glow berlebihan, ilustrasi generik, atau elemen dekoratif "AI slop" (termasuk emoji berlebihan; gunakan ikon SVG garis tipis `stroke-width="1.5"`).
3. **Tipografi Ganda:**
   - **`Inter`**: Seluruh teks antarmuka, judul dokumen, deskripsi, tombol, dan ulasan.
   - **`JetBrains Mono`**: Angka teknis, skor `TF-IDF %`, nomor halaman (`Hal. X`), grid semester `1–8`, pill `#tag`, rating `4.9 / 5.0`, kbd shortcut `/`, dan informasi pipeline.
4. **Tombol & Interaksi:**
   - Primary CTA memakai kontras tinggi putih-di-atas-gelap (`bg-ink text-obsidian hover:bg-white font-semibold`).
   - Mendukung shortcut keyboard global `/` atau `Ctrl+K` (`Cmd+K`) untuk langsung memfokuskan kolom pencarian.
5. **Bahasa Antarmuka:**
   - Gunakan **Bahasa Indonesia** yang lugas, akademik, dan konsisten di seluruh halaman, kecuali label standar internasional yang disepakati seperti `"Continue with Google"`, `"Upload PDF"`, dan `"Download PDF"`.

---

## 5. Keputusan Teknis Penting & Masalah yang Pernah Diselesaikan

Bagian ini mendokumentasikan alasan di balik keputusan teknis yang sudah diambil agar anggota tim atau AI Agent tidak mengembalikan bug lama:

1. **Styling Widget Form Django di `base.html` tanpa Merusak `forms.py`:**
   - Widget di `hub/forms.py` menggunakan class `.form-control`, `.form-select`, dan `.form-check-input` (warisan template Bootstrap awal). Di `base.html`, class tersebut di-styling ulang secara eksplisit memakai CSS dark mode (`color-scheme: dark`, background `#09090B`, `<option>` berlatar `#111114`). Jangan menghapus blok CSS tersebut di `base.html` karena dropdown `<select>` pada browser Windows akan berubah menjadi putih menyilaukan dengan teks tak terbaca.
2. **Urutan `"hub"` Sebelum `"allauth"` di `INSTALLED_APPS`:**
   - `"hub"` diletakkan sebelum `"allauth"`, `"allauth.account"`, dan `"allauth.socialaccount"` agar template override di `hub/templates/account/` dan `hub/templates/socialaccount/` diprioritaskan oleh Django template loader. Jika urutannya dibalik, pengguna yang membatalkan login Google atau mengakses `/accounts/login/` akan melihat halaman putih polos bawaan `allauth`.
3. **Penanganan `unique=True` pada `hub.User.email` & Flag `is_verified`:**
   - Model `hub.User` mewajibkan `email` bersifat unik dan memiliki default `is_verified = False`. `GoogleSocialAccountAdapter` (`hub/adapters.py`) bersama `SOCIALACCOUNT_EMAIL_AUTHENTICATION_AUTO_CONNECT = True` mencegah error `IntegrityError (UNIQUE constraint failed: hub_user.email)` dengan menghubungkan akun Google ke `User` yang memiliki email sama serta mengaktifkan `is_verified = True` secara otomatis.
4. **Dependensi `PyJWT` dan `oauthlib` Wajib Ada di `requirements.txt`:**
   - Provider Google pada `django-allauth` versi 65.x memverifikasi JWT `id_token` menggunakan `PyJWT` (dipasang lewat ekstra `django-allauth[socialaccount]`). Jangan menghapus `PyJWT` atau `oauthlib` dari `requirements.txt`.
5. **Pengaturan Modern `django-allauth` 65.x (Bebas Warning `account.W001`):**
   - Proyek ini menggunakan `SOCIALACCOUNT_ONLY = True` dan `ACCOUNT_EMAIL_VERIFICATION = "none"`. Jangan menambahkan setting usang seperti `ACCOUNT_AUTHENTICATION_METHOD` atau `ACCOUNT_EMAIL_REQUIRED` karena telah *deprecated* di `django-allauth >= 65` dan akan memunculkan warning pada `manage.py check`.
6. **Reset Pointer Stream File (`file_obj.seek(0)`) pada `pdf_parser.py`:**
   - Saat `pdfplumber.open(file_obj)` selesai membaca stream file upload di memori, posisi baca berada di akhir file (EOF). Pemanggilan `file_obj.seek(0)` wajib tetap ada supaya saat `resource.save()` dijalankan setelahnya, file PDF yang tersimpan di `media/uploads/` tidak berukuran 0 byte.
7. **Header Proxy HTTPS di PythonAnywhere (`SECURE_PROXY_SSL_HEADER`):**
   - PythonAnywhere melakukan terminasi HTTPS di reverse proxy depan dan meneruskan request internal ke WSGI via HTTP dengan header `X-Forwarded-Proto: https`. Pengaturan `SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")` saat `not DEBUG` memastikan `django-allauth` membentuk redirect URI Google dengan `https://` (mencegah `Error 400: redirect_uri_mismatch`).
8. **Fallback Aman untuk Nilai Kosong di `.env`:**
   - Pembacaan `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, dan `CSRF_TRUSTED_ORIGINS` di `settings.py` menggunakan `.strip() or ...` sehingga baris kosong seperti `SECRET_KEY=` di `.env` lokal tidak memicu `ImproperlyConfigured`.

---

## 6. Aturan Ketat yang TIDAK BOLEH Dirusak (Guardrails)

Setiap perubahan kode oleh anggota tim maupun Agent AI **wajib mematuhi** aturan berikut:

1. **DILARANG Hardcode Secret di Kode atau Dokumentasi:**
   - Jangan pernah menuliskan nilai asli `SECRET_KEY` produksi, `GOOGLE_CLIENT_ID`, atau `GOOGLE_CLIENT_SECRET` di `settings.py`, template, test, commit message, maupun file markdown.
   - Pastikan `.env` dan `.env.*` (kecuali `!.env.example`) selalu tercatat di `.gitignore`.
2. **JANGAN Merusak Konfigurasi Deployment PythonAnywhere di `akh_project/settings.py`:**
   - Pertahankan pembacaan `DEBUG`, `SECRET_KEY`, `ALLOWED_HOSTS`, dan `CSRF_TRUSTED_ORIGINS` dari `.env` beserta fallback aman untuk pengembangan lokal (`localhost` dan `127.0.0.1`).
   - Pertahankan fungsi `_normalize_origin()` agar setiap entri `CSRF_TRUSTED_ORIGINS` selalu memiliki skema `http://` atau `https://` sesuai aturan Django 4.0+/6.x (`csrf.E001`).
   - Pertahankan blok `if not DEBUG:` untuk `SECURE_PROXY_SSL_HEADER`, `SESSION_COOKIE_SECURE`, dan `CSRF_COOKIE_SECURE`.
3. **JANGAN Mengubah Urutan `WhiteNoiseMiddleware` & Path Static/Media:**
   - `"whitenoise.middleware.WhiteNoiseMiddleware"` harus tetap berada tepat di bawah `"django.middleware.security.SecurityMiddleware"`.
   - Pertahankan `STATIC_URL = "/static/"`, `STATIC_ROOT = BASE_DIR / "staticfiles"`, `MEDIA_URL = "/media/"`, dan `MEDIA_ROOT = BASE_DIR / "media"` (sesuai pemetaan tab *Web → Static files* di PythonAnywhere).
   - Pertahankan blok `if settings.DEBUG: urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)` di `akh_project/urls.py` agar pratinjau `<iframe>` dan unduh PDF berfungsi saat pengembangan lokal.
4. **JANGAN Mengubah `AUTH_USER_MODEL = "hub.User"`:**
   - Mengganti `AUTH_USER_MODEL` di tengah jalan akan merusak skema migrasi `hub`, `admin`, `account`, dan `socialaccount`.
5. **JANGAN Merusak Kontrak Fungsi Service Layer (`pdf_parser.py` & `nlp_engine.py`):**
   - `extract_pdf_by_page()` harus tetap mengembalikan dict `{"pages": list[{"page": int, "text": str}], "full_text": str, "is_scanned": bool}`.
   - `check_duplicate()` harus tetap mengembalikan dict `{"status": "duplicate" | "similar" | "ok", "score": float, "matched_resource": Resource | None}`.
   - `find_page_snippet()` harus tetap mengembalikan `{"page": int, "snippet": str} | None`.
6. **Selalu Jalankan Pemeriksaan Sebelum Commit:**
   - Wajib menjalankan `python manage.py check` (harus menghasilkan `System check identified no issues (0 silenced).`) setelah setiap perubahan.

---

## 7. Daftar Fitur & Perbaikan Selanjutnya (Backlog / Next Steps)

Berikut adalah daftar pengembangan lanjutan yang direkomendasikan untuk dikerjakan anggota tim berikutnya:

1. **Halaman Profil & "Kontribusi Saya" (`/profile/`):**
   - Membuat `profile_view` dan template `hub/templates/hub/profile.html` (selaras dengan *Sleek Dark Mode*) yang menampilkan informasi akun Google aktif, tab **"Materi Diunggah"** (`request.user.uploaded_resources.all()`), dan tab **"Ulasan Saya"**, serta menambahkan tautannya pada navbar `base.html` ketika pengguna login.
2. **Manajemen Materi oleh Pengunggah (Edit & Hapus Materi):**
   - Memberikan izin bagi `resource.uploader` (atau staff/admin) untuk memperbarui metadata/deskripsi atau menghapus dokumen PDF yang salah unggah, termasuk membersihkan file fisik di `media/` bila diperlukan.
3. **Penambahan Field Kode Mata Kuliah (`course_code`) pada `Resource`:**
   - Menambahkan field opsional/terstruktur seperti `CSGE601020` (DDP 1) atau `CSCM602020` (SDA) melalui migrasi baru agar tampilan metadata kartu dokumen dan akurasi pencarian kode mata kuliah semakin tajam.
4. **Pengujian Otomatis (`hub/tests.py`):**
   - Saat ini `hub/tests.py` masih kosong. Perlu ditambahkan unit test & integration test mencakup:
     - Ekstraksi teks & deteksi PDF scan pada `extract_pdf_by_page()`.
     - Tiga cabang ambang batas `check_duplicate()` (`< 50%`, `50–79%`, `>= 80%`), `extract_auto_tags()`, dan `find_page_snippet()`.
     - Alur `GoogleSocialAccountAdapter` untuk akun `@gmail.com` baru maupun akun `hub.User` yang sudah ada.
     - Proteksi `@login_required` pada `/upload/` dan penyimpanan ulasan unik (`update_or_create`) pada `/resource/<pk>/`.
5. **Pembersihan Kode Legacy OTP (Opsional setelah Tim Sepakat):**
   - `hub/services/email_otp.py` serta `RegisterForm` dan `OTPVerifyForm` di `hub/forms.py` merupakan sisa alur autentikasi awal sebelum migrasi ke Google OAuth 2.0. Dapat dibersihkan apabila seluruh anggota tim sudah memastikan tidak ada dependensi ke kode tersebut.
6. **Pagination & Pengurutan Tambahan pada Halaman Katalog (`index.html`):**
   - Menambahkan pagination (mis. 15–20 dokumen per halaman) dan opsi urutan (*Terbaru*, *Rating Tertinggi*, *Paling Relevan dengan Silabus*) ketika tidak sedang melakukan query pencarian TF-IDF, sekaligus menampilkan ringkasan rata-rata bintang pada baris dokumen di `index.html`.
7. **Validasi Ukuran Maksimum File Upload:**
   - Menambahkan batas ukuran file PDF yang wajar di `ResourceUploadForm.clean_file()` (misalnya maks. `15 MB` atau `20 MB`) agar kuota disk PythonAnywhere tetap terjaga.

---

## Lampiran Singkat: Panduan Cepat Setup Lokal & Deploy PythonAnywhere

### A. Menjalankan di Lokal (Windows / macOS / Linux)
1. Buat dan aktifkan virtual environment, lalu pasang dependensi:
   ```bash
   pip install -r requirements.txt
   ```
2. Salin `.env.example` menjadi `.env`, lalu isi `GOOGLE_CLIENT_ID` dan `GOOGLE_CLIENT_SECRET` dari Google Cloud Console (daftarkan Authorized redirect URI `http://127.0.0.1:8000/accounts/google/login/callback/`).
3. Jalankan migrasi dan pemeriksaan sistem:
   ```bash
   python manage.py migrate
   python manage.py check
   python manage.py runserver
   ```

### B. Checklist Deployment ke PythonAnywhere
1. Clone repositori ke PythonAnywhere, buat virtualenv, dan jalankan `pip install -r requirements.txt`.
2. Buat file `.env` di root proyek pada server PythonAnywhere dengan:
   - `DEBUG=False`
   - `SECRET_KEY=<generate-secret-key-acak-panjang>`
   - `ALLOWED_HOSTS=<username>.pythonanywhere.com`
   - `CSRF_TRUSTED_ORIGINS=https://<username>.pythonanywhere.com`
   - `GOOGLE_CLIENT_ID` & `GOOGLE_CLIENT_SECRET` (pastikan `https://<username>.pythonanywhere.com/accounts/google/login/callback/` sudah ditambahkan di Google Cloud Console).
3. Jalankan:
   ```bash
   python manage.py migrate
   python manage.py collectstatic --noinput
   python manage.py check
   ```
4. Pada tab **Web** di dashboard PythonAnywhere:
   - Arahkan **WSGI configuration file** ke `akh_project.wsgi`.
   - Pada bagian **Static files**, tambahkan dua mapping:
     - URL `/static/` -> path absolut ke folder `staticfiles` proyek.
     - URL `/media/` -> path absolut ke folder `media` proyek.
   - Klik **Reload**.
