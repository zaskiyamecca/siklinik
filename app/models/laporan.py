"""Query dasbor dan laporan."""
from .db import fetch_all, fetch_one, pola_cari

SQL_HARI_INI = "SELECT COALESCE(%s, CURDATE()) AS hari_ini"

SQL_JUMLAH_PASIEN = "SELECT COUNT(*) AS total FROM pasien"

SQL_JUMLAH_DOKTER = "SELECT COUNT(*) AS total FROM dokter"

SQL_TOTAL_BULAN = """
    SELECT COUNT(id_kunjungan) AS jumlah_kunjungan,
           COALESCE(SUM(biaya), 0) AS total_pendapatan
    FROM kunjungan
    WHERE YEAR(tgl_kunjungan) = %s AND MONTH(tgl_kunjungan) = %s
"""

# Soal 4c - kinerja dokter pada bulan yang dipilih pengguna.
SQL_KINERJA_DOKTER = """
    -- Soal 4c
    SELECT d.nama_dokter,
           COUNT(k.id_kunjungan) AS jumlah_kunjungan,
           SUM(k.biaya) AS total_pendapatan
    FROM dokter AS d
    INNER JOIN kunjungan AS k ON k.id_dokter = d.id_dokter
    WHERE YEAR(k.tgl_kunjungan) = %s AND MONTH(k.tgl_kunjungan) = %s
    GROUP BY d.id_dokter, d.nama_dokter
    ORDER BY d.nama_dokter
"""

# Soal 4f - komposisi pasien per jenis kelamin.
SQL_KOMPOSISI = """
    -- Soal 4f
    SELECT jenis_kelamin, COUNT(*) AS jumlah_pasien
    FROM pasien
    GROUP BY jenis_kelamin
    ORDER BY jenis_kelamin
"""

# Soal 4g - 5 diagnosa terbanyak (seri diurutkan menurut abjad).
SQL_DIAGNOSA_TERATAS = """
    -- Soal 4g
    SELECT diagnosa, COUNT(*) AS jumlah
    FROM kunjungan
    WHERE diagnosa IS NOT NULL AND diagnosa <> ''
    GROUP BY diagnosa
    ORDER BY jumlah DESC, diagnosa ASC
    LIMIT 5
"""

# Soal 4h - rata-rata biaya per spesialis, termahal di atas.
# Parameter tahun NULL berarti seluruh periode (sesuai soal latihan).
SQL_BIAYA_SPESIALIS = """
    -- Soal 4h
    SELECT d.spesialis, ROUND(AVG(k.biaya), 0) AS rata_biaya
    FROM dokter AS d
    INNER JOIN kunjungan AS k ON k.id_dokter = d.id_dokter
    WHERE d.spesialis LIKE %(pola)s
      AND (%(tahun)s IS NULL
           OR (YEAR(k.tgl_kunjungan) = %(tahun)s
               AND MONTH(k.tgl_kunjungan) = %(bulan)s))
    GROUP BY d.spesialis
    ORDER BY rata_biaya DESC, d.spesialis
"""

# Soal 4j - pasien dengan lebih dari 3 kunjungan dalam satu tahun.
SQL_PASIEN_RUTIN = """
    -- Soal 4j
    SELECT p.nama,
           COUNT(k.id_kunjungan) AS jumlah_kunjungan,
           SUM(k.biaya) AS total_biaya,
           p.id_pasien
    FROM pasien AS p
    INNER JOIN kunjungan AS k ON k.id_pasien = p.id_pasien
    WHERE YEAR(k.tgl_kunjungan) = %(tahun)s
      AND p.nama LIKE %(pola)s
    GROUP BY p.id_pasien, p.nama
    HAVING COUNT(k.id_kunjungan) > 3
    ORDER BY jumlah_kunjungan DESC, p.nama
"""


def hari_ini(acuan):
    return fetch_one(SQL_HARI_INI, (acuan,))["hari_ini"]


def jumlah_pasien():
    return fetch_one(SQL_JUMLAH_PASIEN)["total"]


def jumlah_dokter():
    return fetch_one(SQL_JUMLAH_DOKTER)["total"]


def total_bulan(tahun, bulan):
    return fetch_one(SQL_TOTAL_BULAN, (tahun, bulan))


def kinerja_dokter(tahun, bulan):
    return fetch_all(SQL_KINERJA_DOKTER, (tahun, bulan))


def komposisi_pasien():
    return fetch_all(SQL_KOMPOSISI)


def diagnosa_teratas():
    return fetch_all(SQL_DIAGNOSA_TERATAS)


def biaya_per_spesialis(kata="", periode=None):
    tahun, bulan = periode if periode else (None, None)
    return fetch_all(SQL_BIAYA_SPESIALIS,
                     {"pola": pola_cari(kata), "tahun": tahun, "bulan": bulan})


def pasien_rutin(tahun, kata=""):
    return fetch_all(SQL_PASIEN_RUTIN,
                     {"tahun": tahun, "pola": pola_cari(kata)})
