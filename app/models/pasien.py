"""Query tabel pasien."""
from .db import execute, fetch_all, fetch_one, id_berikutnya, pola_cari

# Soal 4d - kolom usia pada daftar pasien dan filter lansia (> 60 tahun).
# %(acuan)s bernilai NULL pada mode produksi sehingga CURDATE() dipakai.
SQL_DAFTAR = """
    -- Soal 4d
    SELECT p.id_pasien, p.nama, p.jenis_kelamin,
           TIMESTAMPDIFF(YEAR, p.tgl_lahir,
                         COALESCE(%(acuan)s, CURDATE())) AS usia
    FROM pasien AS p
    WHERE (p.nama LIKE %(pola)s OR p.id_pasien LIKE %(pola)s)
      AND (%(lansia)s = 0
           OR TIMESTAMPDIFF(YEAR, p.tgl_lahir,
                            COALESCE(%(acuan)s, CURDATE())) > 60)
    ORDER BY p.id_pasien
    LIMIT %(batas)s OFFSET %(lewati)s
"""

SQL_HITUNG = """
    SELECT COUNT(*) AS total
    FROM pasien AS p
    WHERE (p.nama LIKE %(pola)s OR p.id_pasien LIKE %(pola)s)
      AND (%(lansia)s = 0
           OR TIMESTAMPDIFF(YEAR, p.tgl_lahir,
                            COALESCE(%(acuan)s, CURDATE())) > 60)
"""

SQL_DETAIL = """
    -- Soal 4d (usia satu pasien)
    SELECT p.id_pasien, p.nama, p.tgl_lahir, p.jenis_kelamin, p.alamat,
           TIMESTAMPDIFF(YEAR, p.tgl_lahir,
                         COALESCE(%(acuan)s, CURDATE())) AS usia
    FROM pasien AS p
    WHERE p.id_pasien = %(id)s
"""

# Soal 4b - riwayat kunjungan seorang pasien, terbaru di atas.
# Parameter id_pasien dipakai (bukan nama) karena nama bisa sama.
SQL_RIWAYAT = """
    -- Soal 4b
    SELECT k.tgl_kunjungan, d.nama_dokter, k.diagnosa, k.biaya,
           k.id_kunjungan
    FROM kunjungan AS k
    INNER JOIN pasien AS p ON p.id_pasien = k.id_pasien
    INNER JOIN dokter AS d ON d.id_dokter = k.id_dokter
    WHERE p.id_pasien = %s
    ORDER BY k.tgl_kunjungan DESC, k.id_kunjungan DESC
"""

# Soal 4j - ringkasan satu pasien pada tahun tertentu (lencana "rutin").
SQL_RINGKASAN_TAHUN = """
    -- Soal 4j (satu pasien)
    SELECT COUNT(k.id_kunjungan) AS jumlah_kunjungan,
           COALESCE(SUM(k.biaya), 0) AS total_biaya
    FROM kunjungan AS k
    WHERE k.id_pasien = %s AND YEAR(k.tgl_kunjungan) = %s
"""

SQL_ID_TERAKHIR = """
    SELECT id_pasien FROM pasien
    ORDER BY id_pasien DESC
    LIMIT 1
    FOR UPDATE
"""

SQL_TAMBAH = """
    INSERT INTO pasien (id_pasien, nama, tgl_lahir, jenis_kelamin, alamat)
    VALUES (%(id_pasien)s, %(nama)s, %(tgl_lahir)s, %(jenis_kelamin)s,
            %(alamat)s)
"""

SQL_UBAH = """
    UPDATE pasien
    SET nama = %(nama)s, tgl_lahir = %(tgl_lahir)s,
        jenis_kelamin = %(jenis_kelamin)s, alamat = %(alamat)s
    WHERE id_pasien = %(id_pasien)s
"""

SQL_HAPUS = "DELETE FROM pasien WHERE id_pasien = %s"

# Tanggal kunjungan paling awal, untuk memvalidasi perubahan tanggal lahir.
SQL_KUNJUNGAN_PERTAMA = """
    SELECT MIN(tgl_kunjungan) AS pertama
    FROM kunjungan
    WHERE id_pasien = %s
"""


def daftar(kata, lansia, acuan, batas, lewati):
    params = {"pola": pola_cari(kata), "lansia": int(lansia), "acuan": acuan,
              "batas": batas, "lewati": lewati}
    return fetch_all(SQL_DAFTAR, params)


def hitung(kata, lansia, acuan):
    params = {"pola": pola_cari(kata), "lansia": int(lansia), "acuan": acuan}
    return fetch_one(SQL_HITUNG, params)["total"]


def cari_satu(id_pasien, acuan):
    return fetch_one(SQL_DETAIL, {"id": id_pasien, "acuan": acuan})


def riwayat(id_pasien):
    return fetch_all(SQL_RIWAYAT, (id_pasien,))


def ringkasan_tahun(id_pasien, tahun):
    return fetch_one(SQL_RINGKASAN_TAHUN, (id_pasien, tahun))


def tambah(cur, data):
    """INSERT pasien di dalam transaksi milik pemanggil. Mengembalikan ID."""
    cur.execute(SQL_ID_TERAKHIR)
    terakhir = cur.fetchone()
    id_lama = terakhir["id_pasien"] if terakhir else None
    id_baru = id_berikutnya(id_lama, "P", 4)
    cur.execute(SQL_TAMBAH, {**data, "id_pasien": id_baru})
    return id_baru


def ubah(id_pasien, data):
    return execute(SQL_UBAH, {**data, "id_pasien": id_pasien})


def hapus(id_pasien):
    return execute(SQL_HAPUS, (id_pasien,))


def kunjungan_pertama(id_pasien):
    return fetch_one(SQL_KUNJUNGAN_PERTAMA, (id_pasien,))["pertama"]
