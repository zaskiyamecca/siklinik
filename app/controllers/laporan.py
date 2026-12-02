from flask import Blueprint, render_template, request

from ..models import kunjungan, laporan
from ..utils import baca_periode, hari_ini, kata_cari

bp = Blueprint("laporan", __name__, url_prefix="/laporan")


@bp.route("/")
def index():
    periode = baca_periode(request.args.get("bulan"))
    cari = kata_cari()
    cari_pasien = request.args.get("pasien", "").strip()[:100]
    tahun_ini = hari_ini().year
    tahun = request.args.get("tahun", tahun_ini, type=int)

    pilihan = kunjungan.periode_tersedia()
    daftar_tahun = sorted({t for t, _ in pilihan} | {tahun_ini, tahun},
                          reverse=True)
    biaya = laporan.biaya_per_spesialis(cari, periode)
    return render_template(
        "laporan/index.html", periode=periode, pilihan=pilihan, cari=cari,
        cari_pasien=cari_pasien, tahun=tahun, daftar_tahun=daftar_tahun,
        biaya=biaya,
        grafik={"label": [b["spesialis"] for b in biaya],
                "nilai": [float(b["rata_biaya"]) for b in biaya]},
        rutin=laporan.pasien_rutin(tahun, cari_pasien))
