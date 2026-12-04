# SiKlinik — Sistem Informasi Klinik

Mini proyek mata kuliah **Basis Data Lanjut (Ganjil 2026/2027), Kasus 4**.
Aplikasi web untuk pendaftaran pasien, rekam kunjungan, dan laporan klinik.

| Lapisan   | Teknologi |
|-----------|-----------|
| Basis data| MariaDB / MySQL (`db_klinik`) |
| Backend   | Python, Flask, PyMySQL (raw query + parameter binding) |
| Frontend  | Bootstrap 5, CSS, JavaScript, Chart.js (disertakan lokal, tanpa internet) |

## 1. Prasyarat
- Python 3.10 atau lebih baru
- MariaDB atau MySQL yang sedang berjalan (XAMPP dapat dipakai)

## 2. Instalasi
Jalankan dari folder proyek.

**Windows (PowerShell)**
```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env
```

**Linux / macOS**
```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
```

Buka `.env`, isi `DB_USER` dan `DB_PASSWORD` (bawaan XAMPP: `root` tanpa kata
sandi). Isi juga `SECRET_KEY` agar sesi login tidak hilang saat aplikasi
diulang.

Pada perintah berikut, ganti `python` dengan `.venv\Scripts\python` (Windows)
atau `.venv/bin/python` (Linux/macOS).

## 3. Siapkan basis data
> Skrip `01_schema_dan_data.sql` **menghapus** `db_klinik` lalu membuatnya ulang.

```bash
python scripts/init_db.py
```
Cara lain: impor berurutan lewat phpMyAdmin (tab *Import*):
1. `database/01_schema_dan_data.sql`
2. `database/02_tambahan.sql`

## 4. Buat akun login
Tidak ada akun bawaan (agar tidak ada kredensial di repositori).
```bash
python scripts/buat_user.py
```
Buat misalnya satu akun berperan `petugas` dan satu berperan `kepala`. Kedua
peran memiliki hak akses yang sama; peran hanya ditampilkan di navbar.
Akun harus dibuat ulang setiap kali basis data direset.

## 5. Jalankan
```bash
python run.py
```
Buka <http://127.0.0.1:5000>.

## Tanggal acuan
| `APP_MODE` | Tanggal yang dipakai |
|------------|----------------------|
| `demo`     | 13 November 2026 (`TANGGAL_ACUAN` di `config/config.py`) |
| `produksi` | `CURDATE()` dari server basis data |

Dipakai untuk usia pasien, batas tanggal kunjungan, tahun "pasien rutin", dan
bulan bawaan dasbor (bulan sebelum tanggal acuan, yaitu Oktober 2026 pada mode
demo).

## Fitur dan pemetaan soal
| Soal | Halaman | Fitur | Query (di `app/models/`) |
|------|---------|-------|--------------------------|
| 4a | Dokter | Filter spesialis | `dokter.SQL_PER_SPESIALIS`, `SQL_DAFTAR` |
| 4b | Pasien | Linimasa riwayat kunjungan | `pasien.SQL_RIWAYAT` |
| 4c | Dashboard | Kinerja dokter per bulan | `laporan.SQL_KINERJA_DOKTER` |
| 4d | Pasien | Kolom usia dan filter lansia | `pasien.SQL_DAFTAR` |
| 4e | Dokter | Jumlah pasien berbeda (> 2) | `dokter.SQL_BANYAK_PASIEN` |
| 4f | Dashboard | Komposisi L/P | `laporan.SQL_KOMPOSISI` |
| 4g | Dashboard | 5 diagnosa terbanyak | `laporan.SQL_DIAGNOSA_TERATAS` |
| 4h | Laporan | Rata-rata biaya per spesialis | `laporan.SQL_BIAYA_SPESIALIS` |
| 4i | Dashboard, Dokter | Belum pernah menangani | `dokter.SQL_BELUM_MENANGANI` |
| 4j | Laporan, Pasien | Pasien rutin | `laporan.SQL_PASIEN_RUTIN` |

Fitur lain: CRUD pasien dan dokter, registrasi kunjungan (termasuk pasien baru
dalam satu transaksi), cetak bukti, koreksi kunjungan dengan log waktu,
pencarian, paginasi, konfirmasi hapus, dan pesan ramah untuk pelanggaran
foreign key.

## Aturan bisnis
- Usia tidak disimpan; selalu dihitung dari `tgl_lahir`.
- Biaya harus lebih dari 0; tanggal kunjungan tidak boleh melewati tanggal
  acuan atau mendahului tanggal lahir.
- Data kunjungan tidak dapat dihapus. Koreksi memakai `UPDATE` dan dicatat di
  `log_kunjungan` dalam transaksi yang sama.
- Laporan bulanan memakai pemilih bulan–tahun.

## Keamanan
Parameter binding pada semua input, transaksi untuk DML ganda, kata sandi
disimpan sebagai hash, token CSRF pada setiap formulir, keluaran HTML di-escape,
dan kredensial hanya ada di `.env` (diabaikan Git).
Aplikasi ini ditujukan untuk latihan di komputer lokal; jangan dibuka ke
internet dengan server bawaan Flask.

## Pengujian otomatis
> Uji **mereset** `db_klinik`. Buat ulang akun sesudahnya.

```bash
python -m pip install -r requirements-dev.txt
# Linux/macOS
SIKLINIK_UJI_RESET=1 python -m pytest
# Windows PowerShell
$env:SIKLINIK_UJI_RESET=1; python -m pytest
```
Telah dijalankan pada MariaDB 10.11. MySQL belum diuji.

## Struktur proyek
```
siklinik/
├── app/
│   ├── controllers/     logika halaman
│   ├── models/          seluruh query SQL (berkomentar kode soal)
│   ├── views/           templat halaman
│   ├── format.py        format tanggal dan rupiah
│   └── utils.py         paginasi dan validasi server
├── config/config.py     koneksi DB dan TANGGAL_ACUAN
├── database/            01_schema_dan_data.sql, 02_tambahan.sql
├── public/              CSS, JavaScript, Bootstrap, Chart.js
├── scripts/             init_db.py, buat_user.py
├── tests/               uji otomatis
├── docs/                laporan PDF dan naskah video
└── run.py
```

## Masalah umum
| Gejala | Penyelesaian |
|--------|--------------|
| "Basis data bermasalah" | Pastikan MySQL berjalan, `.env` benar, kedua skrip SQL sudah dijalankan |
| `Access denied` | Periksa `DB_USER` dan `DB_PASSWORD` |
| Port 5000 terpakai | Tambahkan `APP_PORT=5050` pada `.env` |
| Tidak bisa login | Jalankan `python scripts/buat_user.py` |
| `Can't connect to MySQL server` | Buka MySQL (XAMPP atau Services Windows), pastikan statusnya Running, lalu coba lagi |
## Mengunggah ke GitHub/GitLab
Buat repositori kosong, lalu:
```bash
git init
git add .
git status          # pastikan .env TIDAK ikut
git commit -m "Awal proyek SiKlinik"
git branch -M main
git remote add origin <URL-repositori>
git push -u origin main
```
Penugasan menilai kontribusi tiap anggota dari riwayat commit (minimal satu per
anggota per minggu). Setiap anggota sebaiknya mengerjakan dan meng-commit
perubahannya sendiri dengan akun masing-masing.