# Naskah Video Demo SiKlinik (± 8 menit)

Persiapan sebelum merekam:
1. `python scripts/init_db.py` agar data kembali ke data awal.
2. `python scripts/buat_user.py` (akun berperan `kepala`).
3. `APP_MODE=demo` pada `.env`, lalu `python run.py`.
4. Buka editor di folder `app/models/` untuk memperlihatkan query.

Bagilah narasi ke semua anggota. Urutan di bawah penting: bagian yang
menampilkan hasil soal direkam **sebelum** data diubah.

| Waktu | Tindakan di layar | Pokok penjelasan |
|-------|-------------------|------------------|
| 0:00–0:40 | Perkenalan kelompok, login | Tujuan SiKlinik, Flask + MariaDB, arsitektur tiga lapis |
| 0:40–2:00 | Dashboard, pilih **Oktober 2026** | **4c** INNER JOIN, `COUNT`, `SUM`, filter `YEAR`/`MONTH`. **4f** `GROUP BY jenis_kelamin`. **4g** `ORDER BY jumlah DESC LIMIT 5`. **4i** `LEFT JOIN ... IS NULL` |
| 2:00–3:10 | Pasien, klik Budi, filter **Lansia** | **4d** `TIMESTAMPDIFF` terhadap tanggal acuan. **4b** JOIN + `ORDER BY ... DESC`. Lencana rutin (4j) |
| 3:10–4:00 | Dokter, filter **Anak** | **4a** `WHERE spesialis`. **4e** `COUNT(DISTINCT)` + `HAVING > 2`. **4i** kembali; mengapa harus `LEFT JOIN` |
| 4:00–4:40 | Laporan | **4h** `AVG`, `ROUND`, urut termahal. **4j** `HAVING COUNT > 3`; pemilih tahun |
| 4:40–5:40 | Registrasi: cari pasien, tidak ada, daftarkan baru, simpan, **Cetak Bukti** | Alur pendaftaran; INSERT pasien dan kunjungan dalam **satu transaksi** |
| 5:40–6:20 | Registrasi lagi: biaya 0 atau tanggal 14/11/2026 | Validasi sisi klien dan server, aturan bisnis |
| 6:20–6:50 | Koreksi kunjungan, isi alasan | `UPDATE` + `INSERT log_kunjungan` dalam transaksi; tidak ada hapus |
| 6:50–7:30 | Tambah, ubah, hapus satu pasien dan satu dokter baru | CRUD, notifikasi, konfirmasi hapus |
| 7:30–8:00 | Hapus Budi Santoso (gagal), cari + halaman 2 di Kunjungan, Keluar, penutup | Pelanggaran foreign key ditangani ramah; paginasi |

Catatan untuk validasi biaya 0: peramban menahan formulir lebih dulu (validasi
klien). Validasi server dibuktikan lewat `tests/test_aplikasi.py`.

## Latihan tanya jawab
- **Mengapa tanpa subquery?** Aturan penugasan; semua soal selesai dengan JOIN,
  agregat, dan `GROUP BY`/`HAVING`.
- **Beda `WHERE` dan `HAVING`?** `WHERE` menyaring baris sebelum dikelompokkan,
  `HAVING` menyaring hasil kelompok.
- **Mengapa 4i memakai `LEFT JOIN`?** Agar dokter tanpa kunjungan tetap muncul;
  kolom kunjungannya `NULL`.
- **Mengapa `COUNT(DISTINCT id_pasien)`?** Pasien yang datang berulang dihitung
  satu kali.
- **Bagaimana mencegah SQL injection?** Nilai dikirim terpisah sebagai parameter
  (`%s`); PyMySQL meng-escape nilainya sebelum perintah dikirim.
- **Apa yang terjadi bila transaksi gagal di tengah?** `ROLLBACK`; tidak ada
  data setengah tersimpan.
- **Mengapa `FOR UPDATE` saat membuat ID?** Mengunci baris ID terakhir agar dua
  pendaftaran bersamaan tidak mengambil nomor yang sama.
