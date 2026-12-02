"""Menjalankan SiKlinik:  python run.py"""
import os

from app import create_app  # memuat .env lewat config

app = create_app()

if __name__ == "__main__":
    app.run(host=os.getenv("APP_HOST", "127.0.0.1"),
            port=int(os.getenv("APP_PORT", "5000")),
            debug=os.getenv("APP_DEBUG", "0") == "1")
