"""Konfigurasi aplikasi: koneksi basis data dan TANGGAL_ACUAN.

Nilai rahasia dibaca dari berkas .env (tidak ikut ke repositori).
"""
import os
import secrets
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# Mode "demo"     : TANGGAL_ACUAN = 2026-11-13
# Mode "produksi" : TANGGAL_ACUAN = None, sehingga SQL memakai CURDATE()
MODE = os.getenv("APP_MODE", "demo").strip().lower()
TANGGAL_ACUAN = None if MODE == "produksi" else date(2026, 11, 13)


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
    TANGGAL_ACUAN = TANGGAL_ACUAN
    PER_HALAMAN = 10

    DB = {
        "host": os.getenv("DB_HOST", "127.0.0.1"),
        "port": int(os.getenv("DB_PORT", "3306")),
        "user": os.getenv("DB_USER", "root"),
        "password": os.getenv("DB_PASSWORD", ""),
        "database": os.getenv("DB_NAME", "db_klinik"),
    }

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
