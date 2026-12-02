import pymysql
from flask import (Blueprint, current_app, flash, redirect, render_template,
                   request, session, url_for)

from ..format import rupiah, tanggal
from ..models import dokter, kunjungan, pasien
from ..models.db import BatasIdTercapai, transaction
from ..utils import (atau_404, baca_periode, buat_paginasi, hari_ini,
                     kata_cari, validasi_kunjungan, validasi_pasien)

bp = Blueprint("kunjungan", __name__, url_prefix="/kunjungan")


@bp.route("/")
def index():
    cari = kata_cari()
    periode = baca_periode(request.args.get("bulan"))
    halaman = buat_paginasi(kunjungan.hitung(cari, periode))
    return render_template(
        "kunjungan/index.html",
        daftar=kunjungan.daftar(cari, periode, halaman.per_halaman,
                                halaman.lewati),
        halaman=halaman, cari=cari, periode=periode,
        pilihan=kunjungan.periode_tersedia())


@bp.route("/registrasi", methods=["GET", "POST"])
def registrasi():
    """Alur Gambar 26: cari pasien -> (daftar baru) -> periksa -> simpan."""
    acuan = current_app.config["TANGGAL_ACUAN"]
    id_pasien = request.values.get("pasien", "")
    baru = request.values.get("baru") == "1"
    terpilih = None
    if id_pasien and not baru:
        terpilih = atau_404(pasien.cari_satu(id_pasien, acuan))

    daftar_dokter = dokter.semua()
    data, galat = {}, {}

    if request.method == "POST":
        if not baru and not terpilih:
            flash("Pilih pasien terlebih dahulu.", "danger")
            return redirect(url_for("kunjungan.registrasi"))
        data_pasien = None
        if baru:
            data_pasien, galat = validasi_pasien(request.form)
            tgl_lahir = data_pasien["tgl_lahir"]
        else:
            tgl_lahir = terpilih["tgl_lahir"]
        data, galat_kunjungan = validasi_kunjungan(
            request.form, {d["id_dokter"] for d in daftar_dokter}, tgl_lahir)
        galat.update(galat_kunjungan)

        if not galat:
            try:
                # Satu transaksi: INSERT pasien (bila baru) + INSERT kunjungan
                with transaction() as cur:
                    if baru:
                        id_pasien = pasien.tambah(cur, data_pasien)
                    id_kunjungan = kunjungan.tambah(
                        cur, {**data, "id_pasien": id_pasien})
            except (BatasIdTercapai, pymysql.err.IntegrityError,
                    pymysql.err.DataError):
                flash("Registrasi gagal. Tidak ada data yang disimpan.",
                      "danger")
            else:
                flash("Kunjungan berhasil didaftarkan.", "success")
                return redirect(url_for("kunjungan.bukti",
                                        id_kunjungan=id_kunjungan))
        data = request.form

    cari = kata_cari()
    hasil = []
    if cari and not terpilih and not baru:
        hasil = pasien.daftar(cari, False, acuan, 10, 0)
    return render_template(
        "kunjungan/registrasi.html", terpilih=terpilih, baru=baru, cari=cari,
        hasil=hasil, daftar_dokter=daftar_dokter,
        spesialis=dokter.daftar_spesialis(), data=data, galat=galat,
        maks=hari_ini())


def _ringkas(nama_dokter, data):
    return {
        "Dokter": nama_dokter[data["id_dokter"]],
        "Tanggal": tanggal(data["tgl_kunjungan"]),
        "Diagnosa": data["diagnosa"] or "-",
        "Biaya": rupiah(data["biaya"]),
    }


@bp.route("/<int:id_kunjungan>/ubah", methods=["GET", "POST"])
def ubah(id_kunjungan):
    """Koreksi data: UPDATE + catatan waktu, dalam satu transaksi."""
    lama = atau_404(kunjungan.cari_satu(id_kunjungan))
    daftar_dokter = dokter.semua()
    nama_dokter = {d["id_dokter"]: d["nama_dokter"] for d in daftar_dokter}
    data, galat = lama, {}

    if request.method == "POST":
        data, galat = validasi_kunjungan(request.form, set(nama_dokter),
                                         lama["tgl_lahir"])
        alasan = " ".join(request.form.get("alasan", "").split())
        if not alasan:
            galat["alasan"] = "Alasan koreksi wajib diisi."
        elif len(alasan) > 200:
            galat["alasan"] = "Alasan koreksi maksimal 200 karakter."

        if not galat:
            with transaction() as cur:
                sebelum = _ringkas(nama_dokter,
                                   kunjungan.kunci(cur, id_kunjungan))
                sesudah = _ringkas(nama_dokter, data)
                perubahan = "; ".join(
                    f"{kolom}: {sebelum[kolom]} → {sesudah[kolom]}"
                    for kolom in sebelum if sebelum[kolom] != sesudah[kolom])
                if perubahan:
                    kunjungan.ubah(cur, id_kunjungan, data)
                    kunjungan.tambah_log(cur, id_kunjungan,
                                         session["username"], alasan,
                                         perubahan)
            if perubahan:
                flash("Koreksi kunjungan berhasil disimpan.", "success")
            else:
                flash("Tidak ada data yang berubah.", "warning")
            return redirect(url_for("kunjungan.ubah",
                                    id_kunjungan=id_kunjungan))
        data = request.form

    return render_template(
        "kunjungan/ubah.html", lama=lama, data=data, galat=galat,
        daftar_dokter=daftar_dokter, spesialis=dokter.daftar_spesialis(),
        log=kunjungan.log(id_kunjungan), maks=hari_ini())


@bp.route("/<int:id_kunjungan>/bukti")
def bukti(id_kunjungan):
    data = atau_404(kunjungan.cari_satu(id_kunjungan))
    # Usia pada saat berkunjung.
    lahir, tgl = data["tgl_lahir"], data["tgl_kunjungan"]
    usia = tgl.year - lahir.year - ((tgl.month, tgl.day)
                                    < (lahir.month, lahir.day))
    return render_template("kunjungan/bukti.html", k=data, usia=usia)
