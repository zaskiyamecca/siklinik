"""Query tabel tambahan users."""
from .db import execute, fetch_one

SQL_CARI = """
    SELECT username, password_hash, nama_lengkap, peran
    FROM users
    WHERE username = %s
"""

SQL_SIMPAN = """
    INSERT INTO users (username, password_hash, nama_lengkap, peran)
    VALUES (%(username)s, %(password_hash)s, %(nama_lengkap)s, %(peran)s)
    ON DUPLICATE KEY UPDATE
        password_hash = %(password_hash)s,
        nama_lengkap = %(nama_lengkap)s,
        peran = %(peran)s
"""


def cari(username):
    return fetch_one(SQL_CARI, (username,))


def simpan(data):
    return execute(SQL_SIMPAN, data)
