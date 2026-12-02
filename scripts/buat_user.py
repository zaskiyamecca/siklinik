"""Membuat akun login (atau mengganti kata sandi akun yang sudah ada).

Pemakaian:  python scripts/buat_user.py
"""
import sys
from getpass import getpass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from werkzeug.security import generate_password_hash  # noqa: E402

from app import create_app  # noqa: E402
from app.models import user  # noqa: E402


def main():
    username = input("Username          : ").strip()
    nama = input("Nama lengkap      : ").strip()
    peran = input("Peran (petugas/kepala): ").strip().lower()
    sandi = getpass("Kata sandi (min. 8): ")
    ulang = getpass("Ulangi kata sandi : ")

    if not 3 <= len(username) <= 50:
        sys.exit("Username harus 3-50 karakter.")
    if not 1 <= len(nama) <= 100:
        sys.exit("Nama lengkap wajib diisi (maks. 100 karakter).")
    if peran not in ("petugas", "kepala"):
        sys.exit("Peran harus 'petugas' atau 'kepala'.")
    if len(sandi) < 8:
        sys.exit("Kata sandi minimal 8 karakter.")
    if sandi != ulang:
        sys.exit("Kata sandi tidak sama.")

    with create_app().app_context():
        user.simpan({"username": username, "nama_lengkap": nama,
                     "peran": peran,
                     "password_hash": generate_password_hash(sandi)})
    print(f"Akun '{username}' tersimpan.")


if __name__ == "__main__":
    main()
