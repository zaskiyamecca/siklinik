from datetime import timedelta

from flask import Blueprint, redirect, render_template, request, url_for

from ..models import dokter, kunjungan, laporan
from ..utils import baca_periode, hari_ini

bp = Blueprint("dashboard", __name__)


@bp.route("/")
def awal():
    return redirect(url_for("dashboard.index"))


@bp.route("/dashboard")
def index():
    # Bawaan: bulan lengkap terakhir sebelum tanggal acuan (Oktober 2026).
    lalu = hari_ini().replace(day=1) - timedelta(days=1)
    periode = baca_periode(request.args.get("bulan")) or (lalu.year,
                                                          lalu.month)
    pilihan = sorted({*kunjungan.periode_tersedia(), periode,
                      (lalu.year, lalu.month)}, reverse=True)

    komposisi = {b["jenis_kelamin"]: b["jumlah_pasien"]
                 for b in laporan.komposisi_pasien()}
    diagnosa = laporan.diagnosa_teratas()
    return render_template(
        "dashboard/index.html",
        periode=periode, pilihan=pilihan,
        total_pasien=laporan.jumlah_pasien(),
        total_dokter=laporan.jumlah_dokter(),
        total_bulan=laporan.total_bulan(*periode),
        kinerja=laporan.kinerja_dokter(*periode),
        laki=komposisi.get("L", 0), perempuan=komposisi.get("P", 0),
        diagnosa=diagnosa,
        grafik={"label": [d["diagnosa"] for d in diagnosa],
                "nilai": [d["jumlah"] for d in diagnosa]},
        belum=dokter.belum_menangani())
