"""Hasil Soal 4a-4j harus sama dengan dokumen latihan."""
from datetime import date
from decimal import Decimal as D

import pytest

from app.models import dokter, laporan, pasien

ACUAN = date(2026, 11, 13)
ARIF = "dr. Arif Hidayat"
SINTA = "dr. Sinta Wulandari, Sp.A"
TEGUH = "dr. Teguh Prakoso, Sp.PD"


@pytest.fixture(autouse=True)
def konteks(app):
    with app.app_context():
        yield


def kolom(baris, *nama):
    return [tuple(b[n] for n in nama) for b in baris]


def test_4a():
    assert dokter.per_spesialis("Anak") == [{"nama_dokter": SINTA}]


def test_4b():
    hasil = kolom(pasien.riwayat("P001"),
                  "tgl_kunjungan", "nama_dokter", "diagnosa", "biaya")
    assert hasil == [
        (date(2026, 10, 5), ARIF, "Demam", D(150000)),
        (date(2026, 8, 22), TEGUH, "Hipertensi", D(350000)),
        (date(2026, 5, 18), TEGUH, "Hipertensi", D(350000)),
        (date(2026, 2, 10), ARIF, "ISPA", D(150000)),
    ]


def test_4c():
    hasil = kolom(laporan.kinerja_dokter(2026, 10),
                  "nama_dokter", "jumlah_kunjungan", "total_pendapatan")
    assert hasil == [(ARIF, 2, D(300000)), (SINTA, 1, D(200000)),
                     (TEGUH, 2, D(750000))]


def test_4d():
    hasil = kolom(pasien.daftar("", True, ACUAN, 10, 0), "nama", "usia")
    assert hasil == [("Ani Suryani", 68), ("Sri Wahyuni", 64)]


def test_4e():
    assert dokter.banyak_pasien() == [
        {"nama_dokter": TEGUH, "jumlah_pasien": 3}]


def test_4f():
    assert laporan.komposisi_pasien() == [
        {"jenis_kelamin": "L", "jumlah_pasien": 3},
        {"jenis_kelamin": "P", "jumlah_pasien": 3}]


def test_4g():
    hasil = dict(kolom(laporan.diagnosa_teratas(), "diagnosa", "jumlah"))
    # Baris kelima boleh Gastritis atau Diare (sama-sama 1).
    kelima = {k: v for k, v in hasil.items() if v == 1}
    assert len(hasil) == 5 and list(kelima) in (["Diare"], ["Gastritis"])
    assert {k: v for k, v in hasil.items() if v > 1} == {
        "ISPA": 3, "Hipertensi": 3, "Demam": 2, "Diabetes Melitus": 2}


def test_4h():
    assert kolom(laporan.biaya_per_spesialis(), "spesialis", "rata_biaya") == [
        ("Penyakit Dalam", D(370000)), ("Anak", D(200000)),
        ("Umum", D(150000))]


def test_4i():
    assert dokter.belum_menangani() == [
        {"nama_dokter": "dr. Laras Ayu, Sp.KK", "spesialis": "Kulit"}]


def test_4j():
    assert kolom(laporan.pasien_rutin(2026),
                 "nama", "jumlah_kunjungan", "total_biaya") == [
        ("Budi Santoso", 4, D(1000000))]
