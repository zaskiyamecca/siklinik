from flask import (Blueprint, flash, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

from ..models import user

bp = Blueprint("auth", __name__)

# Dipakai agar waktu respons sama saat username tidak ditemukan.
HASH_PALSU = generate_password_hash("tidak-dipakai")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if "username" in session:
        return redirect(url_for("dashboard.index"))
    username = ""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        akun = user.cari(username)
        cocok = check_password_hash(
            akun["password_hash"] if akun else HASH_PALSU, password)
        if akun and cocok:
            session.clear()
            session.update(username=akun["username"],
                           nama=akun["nama_lengkap"], peran=akun["peran"])
            flash(f"Selamat datang, {akun['nama_lengkap']}.", "success")
            return redirect(url_for("dashboard.index"))
        flash("Username atau kata sandi salah.", "danger")
    return render_template("auth/login.html", username=username)


@bp.post("/keluar")
def keluar():
    session.clear()
    flash("Anda sudah keluar.", "success")
    return redirect(url_for("auth.login"))
