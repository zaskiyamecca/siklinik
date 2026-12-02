"""Menjalankan database/01 dan 02 memakai koneksi pada berkas .env.

PERHATIAN: skrip 01 menghapus lalu membuat ulang db_klinik.
Pemakaian:  python scripts/init_db.py          (minta konfirmasi)
            python scripts/init_db.py --ya     (tanpa konfirmasi)
"""
import sys
from pathlib import Path

AKAR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AKAR))

import pymysql  # noqa: E402
from pymysql.constants import CLIENT  # noqa: E402

from config.config import Config  # noqa: E402


def main():
    if "--ya" not in sys.argv:
        jawab = input("db_klinik akan DIHAPUS dan dibuat ulang. "
                      "Lanjut? (y/t) ")
        if jawab.strip().lower() != "y":
            print("Dibatalkan.")
            return
    if Config.DB["database"] != "db_klinik":
        sys.exit("Skrip SQL memakai nama db_klinik. Atur DB_NAME=db_klinik.")
    params = {k: v for k, v in Config.DB.items() if k != "database"}
    koneksi = pymysql.connect(**params, charset="utf8mb4", autocommit=True,
                              client_flag=CLIENT.MULTI_STATEMENTS)
    try:
        with koneksi.cursor() as cur:
            for nama in ("01_schema_dan_data.sql", "02_tambahan.sql"):
                cur.execute((AKAR / "database" / nama).read_text("utf-8"))
                while cur.nextset():
                    pass
                print(f"Selesai: {nama}")
    finally:
        koneksi.close()


if __name__ == "__main__":
    main()
