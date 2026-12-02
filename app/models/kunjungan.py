"""Query tabel kunjungan dan log koreksinya. Tidak ada DELETE."""
from .db import fetch_all, fetch_one, pola_cari

SQL_DAFTAR = """
    SELECT k.id_kunjungan, k.tgl_kunjungan, p.id_pasien, p.nama,
           d.nama_dokter, k.diagnosa, k.biaya
    FROM kunjungan AS k
    INNER JOIN pasien AS p ON p.id_pasien = k.id_pasien
    INNER JOIN dokter AS d ON d.id_dokter = k.id_dokter
    WHERE (p.nama LIKE %(pola)s OR p.id_pasien LIKE %(pola)s
           OR d.nama_dokter LIKE %(pola)s OR k.diagnosa LIKE %(pola)s)
      AND (%(tahun)s IS NULL
           OR (YEAR(k.tgl_kunjungan) = %(tahun)s
               AND MONTH(k.tgl_kunjungan) = %(bulan)s))
    ORDER BY k.tgl_kunjungan DESC, k.id_kunjungan DESC
    LIMIT %(batas)s OFFSET %(lewati)s
"""

SQL_HITUNG = """
    SELECT COUNT(*) AS total
    FROM kunjungan AS k
    INNER JOIN pasien AS p ON p.id_pasien = k.id_pasien
    INNER JOIN dokter AS d ON d.id_dokter = k.id_dokter
    WHERE (p.nama LIKE %(pola)s OR p.id_pasien LIKE %(pola)s
           OR d.nama_dokter LIKE %(pola)s OR k.diagnosa LIKE %(pola)s)
      AND (%(tahun)s IS NULL
           OR (YEAR(k.tgl_kunjungan) = %(tahun)s
               AND MONTH(k.tgl_kunjungan) = %(bulan)s))
"""

SQL_DETAIL = """
    SELECT k.id_kunjungan, k.id_pasien, k.id_dokter, k.tgl_kunjungan,
           k.diagnosa, k.biaya, p.nama, p.tgl_lahir, p.jenis_kelamin,
           p.alamat, d.nama_dokter, d.spesialis
    FROM kunjungan AS k
    INNER JOIN pasien AS p ON p.id_pasien = k.id_pasien
    INNER JOIN dokter AS d ON d.id_dokter = k.id_dokter
    WHERE k.id_kunjungan = %s
"""

SQL_KUNCI = """
    SELECT id_pasien, id_dokter, tgl_kunjungan, diagnosa, biaya
    FROM kunjungan
    WHERE id_kunjungan = %s
    FOR UPDATE
"""

SQL_TAMBAH = """
    INSERT INTO kunjungan
        (id_pasien, id_dokter, tgl_kunjungan, diagnosa, biaya)
    VALUES (%(id_pasien)s, %(id_dokter)s, %(tgl_kunjungan)s,
            %(diagnosa)s, %(biaya)s)
"""

SQL_UBAH = """
    UPDATE kunjungan
    SET id_dokter = %(id_dokter)s, tgl_kunjungan = %(tgl_kunjungan)s,
        diagnosa = %(diagnosa)s, biaya = %(biaya)s
    WHERE id_kunjungan = %(id_kunjungan)s
"""

SQL_TAMBAH_LOG = """
    INSERT INTO log_kunjungan (id_kunjungan, username, alasan, perubahan)
    VALUES (%s, %s, %s, %s)
"""

SQL_LOG = """
    SELECT waktu, username, alasan, perubahan
    FROM log_kunjungan
    WHERE id_kunjungan = %s
    ORDER BY waktu DESC, id_log DESC
"""

SQL_PERIODE = """
    SELECT DISTINCT YEAR(tgl_kunjungan) AS tahun,
                    MONTH(tgl_kunjungan) AS bulan
    FROM kunjungan
    ORDER BY tahun DESC, bulan DESC
"""


def _filter(kata, periode):
    tahun, bulan = periode if periode else (None, None)
    return {"pola": pola_cari(kata), "tahun": tahun, "bulan": bulan}


def daftar(kata, periode, batas, lewati):
    params = {**_filter(kata, periode), "batas": batas, "lewati": lewati}
    return fetch_all(SQL_DAFTAR, params)


def hitung(kata, periode):
    return fetch_one(SQL_HITUNG, _filter(kata, periode))["total"]


def cari_satu(id_kunjungan):
    return fetch_one(SQL_DETAIL, (id_kunjungan,))


def tambah(cur, data):
    cur.execute(SQL_TAMBAH, data)
    return cur.lastrowid


def kunci(cur, id_kunjungan):
    """Membaca dan mengunci satu baris selama transaksi koreksi."""
    cur.execute(SQL_KUNCI, (id_kunjungan,))
    return cur.fetchone()


def ubah(cur, id_kunjungan, data):
    cur.execute(SQL_UBAH, {**data, "id_kunjungan": id_kunjungan})


def tambah_log(cur, id_kunjungan, username, alasan, perubahan):
    cur.execute(SQL_TAMBAH_LOG, (id_kunjungan, username, alasan, perubahan))


def log(id_kunjungan):
    return fetch_all(SQL_LOG, (id_kunjungan,))


def periode_tersedia():
    return [(b["tahun"], b["bulan"]) for b in fetch_all(SQL_PERIODE)]
