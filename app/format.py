"""Format Indonesia untuk tanggal dan uang (dipakai sebagai filter Jinja)."""
from decimal import ROUND_HALF_UP, Decimal

BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
         "Agustus", "September", "Oktober", "November", "Desember"]
BULAN_PENDEK = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu",
                "Sep", "Okt", "Nov", "Des"]


def rupiah(nilai):
    """7650000 -> Rp7.650.000 (sen hanya ditampilkan bila ada)."""
    angka = Decimal(nilai or 0).quantize(Decimal("0.01"), ROUND_HALF_UP)
    bulat, sen = f"{angka:,.2f}".split(".")
    teks = "Rp" + bulat.replace(",", ".")
    return teks if sen == "00" else f"{teks},{sen}"


def rupiah_ringkas(nilai):
    """1250000 -> Rp1,25 jt."""
    angka = Decimal(nilai or 0)
    for batas, satuan in ((Decimal(10**9), "M"), (Decimal(10**6), "jt")):
        if angka >= batas:
            teks = f"{angka / batas:.2f}".rstrip("0").rstrip(".")
            return f"Rp{teks.replace('.', ',')} {satuan}"
    return rupiah(angka)


def tanggal(d):
    """13 Nov 2026"""
    return f"{d.day:02d} {BULAN_PENDEK[d.month - 1]} {d.year}" if d else "-"


def tanggal_angka(d):
    """13/11/2026"""
    return d.strftime("%d/%m/%Y") if d else "-"


def nama_periode(periode):
    """(2026, 10) -> Oktober 2026"""
    tahun, bulan = periode
    return f"{BULAN[bulan - 1]} {tahun}"


def kode_periode(periode):
    """(2026, 10) -> 2026-10"""
    return f"{periode[0]:04d}-{periode[1]:02d}"


def inisial(nama):
    return "".join(kata[0] for kata in nama.split()[:2]).upper()


def daftarkan(app):
    for fungsi in (rupiah, rupiah_ringkas, tanggal, tanggal_angka,
                   nama_periode, kode_periode, inisial):
        app.add_template_filter(fungsi)
