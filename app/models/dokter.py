"""Query tabel dokter."""
from .db import execute, fetch_all, fetch_one, id_berikutnya, pola_cari

# Soal 4a - filter spesialis ('' berarti semua).
# Soal 4e - kolom jumlah pasien berbeda.
# Soal 4i - jumlah_kunjungan = 0 menandai "belum pernah menangani".
SQL_DAFTAR = """
    -- Soal 4a, 4e, 4i
    SELECT d.id_dokter, d.nama_dokter, d.spesialis,
           COUNT(DISTINCT k.id_pasien) AS jumlah_pasien,
           COUNT(k.id_kunjungan) AS jumlah_kunjungan
    FROM dokter AS d
    LEFT JOIN kunjungan AS k ON k.id_dokter = d.id_dokter
    WHERE (%(spesialis)s = '' OR d.spesialis = %(spesialis)s)
      AND (d.nama_dokter LIKE %(pola)s OR d.id_dokter LIKE %(pola)s)
    GROUP BY d.id_dokter, d.nama_dokter, d.spesialis
    ORDER BY d.id_dokter
    LIMIT %(batas)s OFFSET %(lewati)s
"""

SQL_HITUNG = """
    SELECT COUNT(*) AS total
    FROM dokter AS d
    WHERE (%(spesialis)s = '' OR d.spesialis = %(spesialis)s)
      AND (d.nama_dokter LIKE %(pola)s OR d.id_dokter LIKE %(pola)s)
"""

# Soal 4a - nama dokter dengan spesialis tertentu.
SQL_PER_SPESIALIS = """
    -- Soal 4a
    SELECT d.nama_dokter
    FROM dokter AS d
    WHERE d.spesialis = %s
    ORDER BY d.nama_dokter
"""

# Soal 4e: dokter yang menangani lebih dari 2 pasien berbeda.
# COUNT(DISTINCT id_pasien) dipakai agar satu pasien yang datang
# berulang kali hanya dihitung satu kali.
# HAVING dipakai karena syarat > 2 berlaku pada hasil hitungan per dokter,
# sedangkan WHERE hanya menyaring baris sebelum dikelompokkan.
SQL_BANYAK_PASIEN = """
    -- Soal 4e
    SELECT d.nama_dokter, COUNT(DISTINCT k.id_pasien) AS jumlah_pasien
    FROM dokter AS d
    INNER JOIN kunjungan AS k ON k.id_dokter = d.id_dokter
    GROUP BY d.id_dokter, d.nama_dokter
    HAVING COUNT(DISTINCT k.id_pasien) > 2
    ORDER BY jumlah_pasien DESC, d.nama_dokter
"""

# Soal 4i: dokter yang belum pernah menangani kunjungan.
# LEFT JOIN dipakai agar dokter tanpa kunjungan tetap muncul;
# pada dokter seperti itu kolom id_kunjungan bernilai NULL.
# Kondisi WHERE ... IS NULL lalu menyisakan hanya dokter tersebut.
SQL_BELUM_MENANGANI = """
    -- Soal 4i
    SELECT d.nama_dokter, d.spesialis
    FROM dokter AS d
    LEFT JOIN kunjungan AS k ON k.id_dokter = d.id_dokter
    WHERE k.id_kunjungan IS NULL
    ORDER BY d.nama_dokter
"""

SQL_SPESIALIS = "SELECT DISTINCT spesialis FROM dokter ORDER BY spesialis"

SQL_SEMUA = """
    SELECT id_dokter, nama_dokter, spesialis
    FROM dokter
    ORDER BY spesialis, nama_dokter
"""

SQL_DETAIL = """
    SELECT id_dokter, nama_dokter, spesialis
    FROM dokter
    WHERE id_dokter = %s
"""

SQL_ID_TERAKHIR = """
    SELECT id_dokter FROM dokter
    ORDER BY id_dokter DESC
    LIMIT 1
    FOR UPDATE
"""

SQL_TAMBAH = """
    INSERT INTO dokter (id_dokter, nama_dokter, spesialis)
    VALUES (%(id_dokter)s, %(nama_dokter)s, %(spesialis)s)
"""

SQL_UBAH = """
    UPDATE dokter
    SET nama_dokter = %(nama_dokter)s, spesialis = %(spesialis)s
    WHERE id_dokter = %(id_dokter)s
"""

SQL_HAPUS = "DELETE FROM dokter WHERE id_dokter = %s"


def daftar(kata, spesialis, batas, lewati):
    params = {"pola": pola_cari(kata), "spesialis": spesialis,
              "batas": batas, "lewati": lewati}
    return fetch_all(SQL_DAFTAR, params)


def hitung(kata, spesialis):
    params = {"pola": pola_cari(kata), "spesialis": spesialis}
    return fetch_one(SQL_HITUNG, params)["total"]


def per_spesialis(spesialis):
    return fetch_all(SQL_PER_SPESIALIS, (spesialis,))


def banyak_pasien():
    return fetch_all(SQL_BANYAK_PASIEN)


def belum_menangani():
    return fetch_all(SQL_BELUM_MENANGANI)


def daftar_spesialis():
    return [baris["spesialis"] for baris in fetch_all(SQL_SPESIALIS)]


def semua():
    return fetch_all(SQL_SEMUA)


def cari_satu(id_dokter):
    return fetch_one(SQL_DETAIL, (id_dokter,))


def tambah(cur, data):
    cur.execute(SQL_ID_TERAKHIR)
    terakhir = cur.fetchone()
    id_lama = terakhir["id_dokter"] if terakhir else None
    id_baru = id_berikutnya(id_lama, "D", 3)
    cur.execute(SQL_TAMBAH, {**data, "id_dokter": id_baru})
    return id_baru


def ubah(id_dokter, data):
    return execute(SQL_UBAH, {**data, "id_dokter": id_dokter})


def hapus(id_dokter):
    return execute(SQL_HAPUS, (id_dokter,))
