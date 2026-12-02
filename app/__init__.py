"""Pabrik aplikasi Flask SiKlinik."""
import hmac
import secrets

import pymysql
from flask import (Flask, abort, redirect, render_template, request, session,
                   url_for)

from config.config import BASE_DIR, MODE, Config

from . import format as fmt
from .models.db import close_db

BEBAS_LOGIN = {"auth.login", "static"}


def create_app(overrides=None):
    app = Flask(__name__, template_folder="views",
                static_folder=str(BASE_DIR / "public"),
                static_url_path="/static")
    app.config.from_object(Config)
    app.config.update(overrides or {})
    app.teardown_appcontext(close_db)
    fmt.daftarkan(app)

    from .controllers import (auth, dashboard, dokter, kunjungan, laporan,
                              pasien)
    for modul in (auth, dashboard, pasien, dokter, kunjungan, laporan):
        app.register_blueprint(modul.bp)

    def csrf_token():
        if "csrf" not in session:
            session["csrf"] = secrets.token_hex(16)
        return session["csrf"]

    @app.before_request
    def jaga_akses():
        if request.method == "POST":
            kirim = request.form.get("csrf_token", "")
            simpan = session.get("csrf", "")
            if not simpan or not hmac.compare_digest(kirim.encode(),
                                                     simpan.encode()):
                abort(400, "Sesi formulir kedaluwarsa. Muat ulang halaman.")
        if (request.endpoint and request.endpoint not in BEBAS_LOGIN
                and "username" not in session):
            return redirect(url_for("auth.login"))
        return None

    @app.context_processor
    def global_templat():
        return {"csrf_token": csrf_token, "mode_app": MODE,
                "acuan": app.config["TANGGAL_ACUAN"]}

    def halaman_galat(kode, judul, pesan):
        return render_template("error/galat.html", kode=kode, judul=judul,
                               pesan=pesan), kode

    @app.errorhandler(400)
    def galat_400(e):
        return halaman_galat(400, "Permintaan tidak valid", e.description)

    @app.errorhandler(404)
    def galat_404(_e):
        return halaman_galat(404, "Data tidak ditemukan",
                             "Halaman atau data yang diminta tidak ada.")

    @app.errorhandler(pymysql.err.OperationalError)
    @app.errorhandler(pymysql.err.ProgrammingError)
    def galat_db(e):
        app.logger.error("Galat basis data: %s", e)
        return halaman_galat(
            500, "Basis data bermasalah",
            "Periksa apakah MySQL/MariaDB berjalan, isi berkas .env benar, "
            "dan kedua skrip SQL sudah dijalankan.")

    return app
