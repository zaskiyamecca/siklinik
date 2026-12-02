"""Akses basis data (PyMySQL, raw query).

Semua nilai dari pengguna dikirim sebagai parameter (%s) terpisah dari
teks SQL, tidak pernah digabung ke dalam string query.
"""
from contextlib import contextmanager

import pymysql
from flask import current_app, g
from pymysql.cursors import DictCursor


def get_db():
    """Satu koneksi per request."""
    if "db" not in g:
        g.db = pymysql.connect(
            **current_app.config["DB"],
            charset="utf8mb4",
            cursorclass=DictCursor,
            autocommit=True,
        )
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def fetch_all(sql, params=None):
    with get_db().cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall()


def fetch_one(sql, params=None):
    with get_db().cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchone()


def execute(sql, params=None):
    """Untuk satu perintah DML. Mengembalikan jumlah baris terubah."""
    with get_db().cursor() as cur:
        return cur.execute(sql, params)


class BatasIdTercapai(Exception):
    pass


@contextmanager
def transaction():
    """START TRANSACTION ... COMMIT, atau ROLLBACK bila terjadi galat.

    Pemakaian:
        with transaction() as cur:
            cur.execute(...)
            cur.execute(...)
    """
    db = get_db()
    db.begin()
    try:
        with db.cursor() as cur:
            yield cur
        db.commit()
    except Exception:
        db.rollback()
        raise


def pola_cari(kata):
    """Pola LIKE; karakter %, _ dan \\ dari pengguna diperlakukan harfiah."""
    aman = kata.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{aman}%"


def id_berikutnya(id_terakhir, awalan, panjang):
    """P006 -> P007 (CHAR(4)), D04 -> D05 (CHAR(3))."""
    lebar = panjang - len(awalan)
    nomor = int(id_terakhir[len(awalan):]) + 1 if id_terakhir else 1
    if nomor >= 10**lebar:
        raise BatasIdTercapai(f"Nomor ID berawalan {awalan} sudah habis.")
    return f"{awalan}{nomor:0{lebar}d}"
