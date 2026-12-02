"""Paginasi, pembacaan parameter, dan validasi sisi server."""
import re
from datetime import date
from decimal import Decimal, InvalidOperation
from math import ceil

from flask import abort, current_app, g, request

from .models import laporan


def hari_ini():
    """Tanggal acuan (mode demo) atau CURDATE() (mode produksi)."""
    if "hari_ini" not in g:
        acuan = current_app.config["TANGGAL_ACUAN"]
        nilai = laporan.hari_ini(acuan)
        g.hari_ini = (date.fromisoformat(nilai) if isinstance(nilai, str)
                      else nilai)
    return g.hari_ini


class Paginasi:
    def __init__(self, total, per_halaman):
        self.total = total
        self.per_halaman = per_halaman
        self.jumlah = max(1, ceil(total / per_halaman))
        diminta = request.args.get("hal", 1, type=int)
        self.hal = min(max(diminta, 1), self.jumlah)
        self.lewati = (self.hal - 1) * per_halaman


def buat_paginasi(total):
    return Paginasi(total, current_app.config["PER_HALAMAN"])


def kata_cari():
    return request.args.get("cari", "").strip()[:100]


def baca_periode(teks):
    """'2026-10' -> (2026, 10); kosong atau salah -> None."""
    cocok = re.fullmatch(r"([0-9]{4})-(0[1-9]|1[0-2])", teks or "")
    if not cocok:
        return None
    return int(cocok.group(1)), int(cocok.group(2))


def atau_404(nilai):
    if not nilai:
        abort(404)
    return nilai


# ---------------------------------------------------------------- validasi
def _teks(form, kunci, label, maks, galat, wajib=True):
    nilai = " ".join(form.get(kunci, "").split())
    if wajib and not nilai:
        galat[kunci] = f"{label} wajib diisi."
    elif len(nilai) > maks:
        galat[kunci] = f"{label} maksimal {maks} karakter."
    return nilai


def _tanggal(form, kunci, label, galat):
    teks = form.get(kunci, "").strip()
    try:
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", teks):
            raise ValueError
        nilai = date.fromisoformat(teks)
    except ValueError:
        galat[kunci] = f"{label} wajib diisi dengan tanggal yang benar."
        return None
    if nilai.year < 1900:
        galat[kunci] = f"{label} tidak boleh sebelum tahun 1900."
        return None
    return nilai


def validasi_pasien(form):
    galat = {}
    data = {
        "nama": _teks(form, "nama", "Nama", 50, galat),
        "tgl_lahir": _tanggal(form, "tgl_lahir", "Tanggal lahir", galat),
        "jenis_kelamin": form.get("jenis_kelamin", ""),
        "alamat": _teks(form, "alamat", "Alamat", 100, galat, wajib=False),
    }
    if data["jenis_kelamin"] not in ("L", "P"):
        galat["jenis_kelamin"] = "Pilih jenis kelamin."
    if data["tgl_lahir"] and data["tgl_lahir"] > hari_ini():
        galat["tgl_lahir"] = ("Tanggal lahir tidak boleh melewati "
                              "tanggal acuan.")
    data["alamat"] = data["alamat"] or None
    return data, galat


def validasi_dokter(form):
    galat = {}
    data = {
        "nama_dokter": _teks(form, "nama_dokter", "Nama dokter", 50, galat),
        "spesialis": _teks(form, "spesialis", "Spesialis", 30, galat),
    }
    return data, galat


def validasi_kunjungan(form, daftar_id_dokter, tgl_lahir=None):
    galat = {}
    data = {
        "id_dokter": form.get("id_dokter", ""),
        "tgl_kunjungan": _tanggal(form, "tgl_kunjungan", "Tanggal kunjungan",
                                  galat),
        "diagnosa": _teks(form, "diagnosa", "Diagnosa", 50, galat),
        "biaya": None,
    }
    if data["id_dokter"] not in daftar_id_dokter:
        galat["id_dokter"] = "Pilih dokter dari daftar."

    tgl = data["tgl_kunjungan"]
    if tgl and tgl > hari_ini():
        galat["tgl_kunjungan"] = ("Tanggal kunjungan tidak boleh melewati "
                                  "tanggal acuan.")
    elif tgl and tgl_lahir and tgl < tgl_lahir:
        galat["tgl_kunjungan"] = ("Tanggal kunjungan tidak boleh sebelum "
                                  "tanggal lahir pasien.")

    teks = form.get("biaya", "").strip()
    try:
        # Hanya angka biasa dengan maksimal 2 desimal (DECIMAL(12,2)).
        if not re.fullmatch(r"-?[0-9]+(\.[0-9]{1,2})?", teks):
            raise InvalidOperation
        biaya = Decimal(teks)
    except InvalidOperation:
        galat["biaya"] = "Biaya wajib berupa angka, contoh 150000."
    else:
        if biaya <= 0:
            galat["biaya"] = "Biaya harus lebih dari 0."
        elif biaya >= Decimal(10**10):
            galat["biaya"] = "Biaya terlalu besar."
        data["biaya"] = biaya
    return data, galat
