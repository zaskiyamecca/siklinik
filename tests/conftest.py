"""Uji otomatis memakai MySQL/MariaDB sungguhan.

PERHATIAN: setiap uji MENGHAPUS dan membuat ulang db_klinik.
Jalankan hanya dengan sengaja:
    Linux/macOS : SIKLINIK_UJI_RESET=1 python -m pytest
    PowerShell  : $env:SIKLINIK_UJI_RESET=1; python -m pytest
Setelah uji, akun login perlu dibuat ulang (scripts/buat_user.py).
"""
import os
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest
from werkzeug.security import generate_password_hash

AKAR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AKAR))

from app import create_app  # noqa: E402
from app.models import user  # noqa: E402

SANDI = "sandi-uji-123"


@pytest.fixture
def app():
    if os.getenv("SIKLINIK_UJI_RESET") != "1":
        pytest.skip("Atur SIKLINIK_UJI_RESET=1 (db_klinik akan direset).")
    subprocess.run([sys.executable, str(AKAR / "scripts" / "init_db.py"),
                    "--ya"], check=True, capture_output=True)
    app = create_app({"TESTING": True, "TANGGAL_ACUAN": date(2026, 11, 13)})
    with app.app_context():
        user.simpan({"username": "uji", "nama_lengkap": "Petugas Uji",
                     "peran": "petugas",
                     "password_hash": generate_password_hash(SANDI)})
    return app


class Klien:
    def __init__(self, app):
        self.c = app.test_client()

    def token(self):
        self.c.get("/login")
        with self.c.session_transaction() as s:
            if "csrf" not in s:
                s["csrf"] = "token-uji"
            return s["csrf"]

    def get(self, url):
        return self.c.get(url)

    def post(self, url, data=None, **kw):
        data = {**(data or {}), "csrf_token": self.token()}
        return self.c.post(url, data=data, follow_redirects=True, **kw)


@pytest.fixture
def anonim(app):
    return Klien(app)


@pytest.fixture
def klien(app):
    k = Klien(app)
    k.post("/login", {"username": "uji", "password": SANDI})
    return k
