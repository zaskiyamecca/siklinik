import pymysql
from flask import (Blueprint, flash, redirect, render_template, request,
                   url_for)

from ..models import dokter
from ..models.db import BatasIdTercapai, transaction
from ..utils import atau_404, buat_paginasi, kata_cari, validasi_dokter

bp = Blueprint("dokter", __name__, url_prefix="/dokter")


@bp.route("/")
def index():
    cari = kata_cari()
    spesialis = request.args.get("spesialis", "")[:30]
    halaman = buat_paginasi(dokter.hitung(cari, spesialis))
    return render_template(
        "dokter/index.html",
        daftar=dokter.daftar(cari, spesialis, halaman.per_halaman,
                             halaman.lewati),
        halaman=halaman, cari=cari, spesialis=spesialis,
        pilihan=dokter.daftar_spesialis(),
        hasil_4a=dokter.per_spesialis(spesialis) if spesialis else [],
        banyak=dokter.banyak_pasien(), belum=dokter.belum_menangani())


def _form(data, galat, id_dokter):
    return render_template("dokter/form.html", data=data, galat=galat,
                           id_dokter=id_dokter,
                           pilihan=dokter.daftar_spesialis())


@bp.route("/tambah", methods=["GET", "POST"])
def tambah():
    data, galat = {}, {}
    if request.method == "POST":
        data, galat = validasi_dokter(request.form)
        if not galat:
            try:
                with transaction() as cur:
                    id_baru = dokter.tambah(cur, data)
            except BatasIdTercapai as e:
                flash(str(e), "danger")
            except pymysql.err.IntegrityError:
                flash("Dokter gagal disimpan. Silakan coba lagi.", "danger")
            else:
                flash(f"Dokter {data['nama_dokter']} ({id_baru}) berhasil "
                      "ditambahkan.", "success")
                return redirect(url_for("dokter.index"))
    return _form(data, galat, None)


@bp.route("/<id_dokter>/ubah", methods=["GET", "POST"])
def ubah(id_dokter):
    data, galat = atau_404(dokter.cari_satu(id_dokter)), {}
    if request.method == "POST":
        data, galat = validasi_dokter(request.form)
        if not galat:
            dokter.ubah(id_dokter, data)
            flash(f"Data {data['nama_dokter']} berhasil diubah.", "success")
            return redirect(url_for("dokter.index"))
    return _form(data, galat, id_dokter)


@bp.post("/<id_dokter>/hapus")
def hapus(id_dokter):
    data = atau_404(dokter.cari_satu(id_dokter))
    try:
        dokter.hapus(id_dokter)
    except pymysql.err.IntegrityError as e:
        if e.args[0] != 1451:
            raise
        flash(f"{data['nama_dokter']} tidak dapat dihapus karena memiliki "
              "riwayat kunjungan.", "danger")
    else:
        flash(f"{data['nama_dokter']} berhasil dihapus.", "success")
    return redirect(url_for("dokter.index"))
