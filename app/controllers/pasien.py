import pymysql
from flask import (Blueprint, current_app, flash, redirect, render_template,
                   request, url_for)

from ..models import pasien
from ..models.db import BatasIdTercapai, transaction
from ..utils import (atau_404, buat_paginasi, hari_ini, kata_cari,
                     validasi_pasien)

bp = Blueprint("pasien", __name__, url_prefix="/pasien")


@bp.route("/")
@bp.route("/<id_pasien>")
def index(id_pasien=None):
    """Pola master-detail: daftar di kiri, profil pasien di kanan."""
    acuan = current_app.config["TANGGAL_ACUAN"]
    cari = kata_cari()
    filter_ = "lansia" if request.args.get("filter") == "lansia" else "semua"
    lansia = filter_ == "lansia"
    halaman = buat_paginasi(pasien.hitung(cari, lansia, acuan))
    daftar = pasien.daftar(cari, lansia, acuan, halaman.per_halaman,
                           halaman.lewati)

    if id_pasien:
        terpilih = atau_404(pasien.cari_satu(id_pasien, acuan))
    else:
        terpilih = (pasien.cari_satu(daftar[0]["id_pasien"], acuan)
                    if daftar else None)

    riwayat, ringkasan = [], None
    tahun = hari_ini().year
    if terpilih:
        riwayat = pasien.riwayat(terpilih["id_pasien"])
        ringkasan = pasien.ringkasan_tahun(terpilih["id_pasien"], tahun)

    return render_template(
        "pasien/index.html", daftar=daftar, halaman=halaman, cari=cari,
        filter_=filter_, terpilih=terpilih, riwayat=riwayat,
        ringkasan=ringkasan, tahun=tahun)


@bp.route("/tambah", methods=["GET", "POST"])
def tambah():
    data, galat = {}, {}
    if request.method == "POST":
        data, galat = validasi_pasien(request.form)
        if not galat:
            try:
                with transaction() as cur:
                    id_baru = pasien.tambah(cur, data)
            except (BatasIdTercapai, pymysql.err.IntegrityError):
                flash("Pasien gagal disimpan. Silakan coba lagi.", "danger")
            else:
                flash(f"Pasien {data['nama']} ({id_baru}) berhasil "
                      "ditambahkan.", "success")
                return redirect(url_for("pasien.index", id_pasien=id_baru))
        data = request.form
    return render_template("pasien/form.html", data=data, galat=galat,
                           id_pasien=None, maks=hari_ini())


@bp.route("/<id_pasien>/ubah", methods=["GET", "POST"])
def ubah(id_pasien):
    lama = atau_404(pasien.cari_satu(id_pasien,
                                     current_app.config["TANGGAL_ACUAN"]))
    data, galat = lama, {}
    if request.method == "POST":
        data, galat = validasi_pasien(request.form)
        pertama = pasien.kunjungan_pertama(id_pasien)
        if (pertama and data["tgl_lahir"] and data["tgl_lahir"] > pertama):
            galat["tgl_lahir"] = ("Tanggal lahir tidak boleh setelah "
                                  "kunjungan pertama pasien.")
        if not galat:
            pasien.ubah(id_pasien, data)
            flash(f"Data pasien {data['nama']} berhasil diubah.", "success")
            return redirect(url_for("pasien.index", id_pasien=id_pasien))
        data = request.form
    return render_template("pasien/form.html", data=data, galat=galat,
                           id_pasien=id_pasien, maks=hari_ini())


@bp.post("/<id_pasien>/hapus")
def hapus(id_pasien):
    data = atau_404(pasien.cari_satu(id_pasien,
                                     current_app.config["TANGGAL_ACUAN"]))
    try:
        pasien.hapus(id_pasien)
    except pymysql.err.IntegrityError as e:
        if e.args[0] != 1451:  # bukan pelanggaran foreign key
            raise
        flash(f"Pasien {data['nama']} tidak dapat dihapus karena memiliki "
              "riwayat kunjungan.", "danger")
        return redirect(url_for("pasien.index", id_pasien=id_pasien))
    flash(f"Pasien {data['nama']} berhasil dihapus.", "success")
    return redirect(url_for("pasien.index"))
