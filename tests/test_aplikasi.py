"""Alur halaman, CRUD, aturan bisnis, transaksi, dan keamanan."""
import ast
import re
from datetime import date
from pathlib import Path

import pytest

from app.format import rupiah, rupiah_ringkas, tanggal
from app.models import kunjungan as m_kunjungan
from app.models.db import fetch_all, fetch_one

AKAR = Path(__file__).resolve().parent.parent
PASIEN = {"nama": "Dina Uji", "tgl_lahir": "2000-01-01",
          "jenis_kelamin": "P", "alamat": "Jl. Uji 1"}
KUNJUNGAN = {"id_dokter": "D01", "tgl_kunjungan": "2026-11-13",
             "diagnosa": "Migrain", "biaya": "175000"}


def satu(app, sql, params=None):
    with app.app_context():
        return fetch_one(sql, params)


def jumlah(app, tabel):
    return satu(app, f"SELECT COUNT(*) AS n FROM {tabel}")["n"]


def teks(respons):
    return respons.get_data(as_text=True)


# ------------------------------------------------------------- statis
def semua_query():
    """Semua konstanta SQL_* pada lapisan model."""
    for berkas in (AKAR / "app" / "models").glob("*.py"):
        for simpul in ast.parse(berkas.read_text("utf-8")).body:
            if (isinstance(simpul, ast.Assign)
                    and simpul.targets[0].id.startswith("SQL_")):
                yield simpul.targets[0].id, simpul.value.value


def test_tanpa_subquery():
    daftar = list(semua_query())
    assert len(daftar) > 20
    for nama, sql in daftar:
        tanpa_komentar = re.sub(r"--[^\n]*", "", sql)
        assert len(re.findall(r"\bSELECT\b", tanpa_komentar, re.I)) <= 1, nama


def test_setiap_soal_berkomentar():
    gabung = "\n".join(sql for _, sql in semua_query())
    for huruf in "abcdefghij":
        assert re.search(rf"-- Soal [^\n]*4{huruf}", gabung), huruf


def test_format_indonesia():
    assert rupiah(7650000) == "Rp7.650.000"
    assert rupiah("150000.50") == "Rp150.000,50"
    assert rupiah_ringkas(1250000) == "Rp1,25 jt"
    assert tanggal(date(2026, 11, 13)) == "13 Nov 2026"


# ------------------------------------------------------------- akses
@pytest.mark.parametrize("url", ["/dashboard", "/pasien/", "/dokter/",
                                 "/kunjungan/", "/laporan/",
                                 "/kunjungan/1/bukti"])
def test_wajib_login(anonim, url):
    r = anonim.get(url)
    assert r.status_code == 302 and "/login" in r.location


def test_login_salah(anonim):
    r = anonim.post("/login", {"username": "uji", "password": "salah"})
    assert "Username atau kata sandi salah" in teks(r)


def test_csrf_ditolak(app, klien):
    r = klien.c.post("/pasien/P006/hapus", data={})
    assert r.status_code == 400 and jumlah(app, "pasien") == 6


def test_keluar(klien):
    klien.post("/keluar")
    assert klien.get("/dashboard").status_code == 302


# ------------------------------------------------------------- halaman
@pytest.mark.parametrize("url", [
    "/dashboard", "/dashboard?bulan=2026-10", "/dashboard?bulan=ngawur",
    "/pasien/", "/pasien/P001", "/pasien/?filter=lansia", "/pasien/?cari=zzz",
    "/pasien/tambah", "/pasien/P001/ubah", "/dokter/",
    "/dokter/?spesialis=Anak", "/dokter/tambah", "/dokter/D01/ubah",
    "/kunjungan/", "/kunjungan/?hal=2", "/kunjungan/?hal=999",
    "/kunjungan/?bulan=2026-10", "/kunjungan/registrasi",
    "/kunjungan/registrasi?cari=budi", "/kunjungan/registrasi?pasien=P001",
    "/kunjungan/registrasi?baru=1", "/kunjungan/1/ubah",
    "/kunjungan/1/bukti", "/laporan/", "/laporan/?bulan=2026-10&tahun=2025"])
def test_halaman_terbuka(klien, url):
    assert klien.get(url).status_code == 200


@pytest.mark.parametrize("url", ["/pasien/P999", "/dokter/D99/ubah",
                                 "/kunjungan/999/bukti", "/tidak-ada"])
def test_404(klien, url):
    assert klien.get(url).status_code == 404


def test_dashboard_oktober(klien):
    isi = teks(klien.get("/dashboard?bulan=2026-10"))
    assert "Rp1,25 jt" in isi and "Rp750.000" in isi


def test_paginasi_kunjungan(klien):
    assert "12 data · halaman 1 dari 2" in teks(klien.get("/kunjungan/"))


def test_pencarian_aman(app, klien):
    for kata in ("' OR 1=1 --", "%", "_"):
        r = klien.c.get("/pasien/", query_string={"cari": kata})
        assert "Pasien tidak ditemukan" in teks(r)
    assert jumlah(app, "pasien") == 6


def test_nama_diescape(klien):
    r = klien.post("/pasien/tambah", {**PASIEN, "nama": "<script>x</script>"})
    assert "<script>x</script>" not in teks(r)


# ------------------------------------------------------------- pasien
def test_crud_pasien(app, klien):
    r = klien.post("/pasien/tambah", PASIEN)
    assert "(P007) berhasil ditambahkan" in teks(r)
    r = klien.post("/pasien/P007/ubah", {**PASIEN, "nama": "Dina Baru"})
    assert "berhasil diubah" in teks(r)
    r = klien.post("/pasien/P007/hapus")
    assert "berhasil dihapus" in teks(r) and jumlah(app, "pasien") == 6


def test_hapus_pasien_berelasi(app, klien):
    r = klien.post("/pasien/P001/hapus")
    assert "tidak dapat dihapus karena memiliki riwayat" in teks(r)
    assert jumlah(app, "pasien") == 6


@pytest.mark.parametrize("ubahan", [
    {"nama": "  "}, {"nama": "x" * 51}, {"tgl_lahir": "2026-11-14"},
    {"tgl_lahir": "31/12/2000"}, {"jenis_kelamin": "X"}])
def test_validasi_pasien(app, klien, ubahan):
    r = klien.post("/pasien/tambah", {**PASIEN, **ubahan})
    assert "is-invalid" in teks(r) and jumlah(app, "pasien") == 6


def test_tgl_lahir_tidak_melewati_kunjungan(klien):
    r = klien.post("/pasien/P001/ubah", {**PASIEN, "tgl_lahir": "2026-06-01"})
    assert "kunjungan pertama" in teks(r)


# ------------------------------------------------------------- dokter
def test_crud_dokter(app, klien):
    data = {"nama_dokter": "dr. Uji", "spesialis": "Gigi"}
    assert "(D05) berhasil" in teks(klien.post("/dokter/tambah", data))
    r = klien.post("/dokter/D05/ubah", {**data, "spesialis": "Mata"})
    assert "berhasil diubah" in teks(r)
    assert "berhasil dihapus" in teks(klien.post("/dokter/D05/hapus"))
    assert jumlah(app, "dokter") == 4


def test_hapus_dokter_berelasi(app, klien):
    r = klien.post("/dokter/D01/hapus")
    assert "tidak dapat dihapus karena memiliki riwayat" in teks(r)
    assert jumlah(app, "dokter") == 4


# ------------------------------------------------------------- kunjungan
def test_registrasi_pasien_lama(app, klien):
    r = klien.post("/kunjungan/registrasi", {**KUNJUNGAN, "pasien": "P001"})
    assert "Bukti Kunjungan" in teks(r) and "Rp175.000" in teks(r)
    assert jumlah(app, "kunjungan") == 13


def test_registrasi_pasien_baru(app, klien):
    r = klien.post("/kunjungan/registrasi",
                   {**PASIEN, **KUNJUNGAN, "baru": "1"})
    assert "Dina Uji (P007)" in teks(r)
    assert jumlah(app, "pasien") == 7 and jumlah(app, "kunjungan") == 13


def test_rollback_bila_insert_kunjungan_gagal(app, klien, monkeypatch):
    """INSERT pasien sudah jalan, INSERT kunjungan gagal -> keduanya batal."""
    asli = m_kunjungan.tambah

    def gagal(cur, data):
        return asli(cur, {**data, "id_dokter": "XXX"})  # melanggar FK

    monkeypatch.setattr(m_kunjungan, "tambah", gagal)
    r = klien.post("/kunjungan/registrasi",
                   {**PASIEN, **KUNJUNGAN, "baru": "1"})
    assert "Tidak ada data yang disimpan" in teks(r)
    assert jumlah(app, "pasien") == 6 and jumlah(app, "kunjungan") == 12


@pytest.mark.parametrize("ubahan", [
    {"biaya": "0"}, {"biaya": "-5000"}, {"biaya": "abc"}, {"biaya": "NaN"},
    {"biaya": "1e20"}, {"biaya": "10000000000"},
    {"tgl_kunjungan": "2026-11-14"}, {"tgl_kunjungan": "1980-01-01"},
    {"id_dokter": "D99"}, {"diagnosa": ""}])
def test_validasi_kunjungan(app, klien, ubahan):
    r = klien.post("/kunjungan/registrasi",
                   {**KUNJUNGAN, **ubahan, "pasien": "P001"})
    assert "is-invalid" in teks(r) and jumlah(app, "kunjungan") == 12


def test_koreksi_tercatat(app, klien):
    data = {"id_dokter": "D01", "tgl_kunjungan": "2026-02-10",
            "diagnosa": "ISPA", "biaya": "165000", "alasan": "Salah ketik"}
    r = klien.post("/kunjungan/1/ubah", data)
    assert "Koreksi kunjungan berhasil" in teks(r)
    assert "Rp150.000 → Rp165.000" in teks(r)
    assert jumlah(app, "log_kunjungan") == 1


def test_koreksi_tanpa_perubahan(app, klien):
    data = {"id_dokter": "D01", "tgl_kunjungan": "2026-02-10",
            "diagnosa": "ISPA", "biaya": "150000.00", "alasan": "Cek"}
    r = klien.post("/kunjungan/1/ubah", data)
    assert "Tidak ada data yang berubah" in teks(r)
    assert jumlah(app, "log_kunjungan") == 0


def test_koreksi_wajib_alasan(app, klien):
    r = klien.post("/kunjungan/1/ubah", {**KUNJUNGAN, "alasan": ""})
    assert "Alasan koreksi wajib diisi" in teks(r)
    assert jumlah(app, "log_kunjungan") == 0


def test_rollback_bila_log_gagal(app, klien, monkeypatch):
    def gagal(*_):
        raise RuntimeError("log gagal")

    monkeypatch.setattr(m_kunjungan, "tambah_log", gagal)
    app.config["TESTING"] = False
    app.config["PROPAGATE_EXCEPTIONS"] = False
    r = klien.post("/kunjungan/1/ubah", {**KUNJUNGAN, "alasan": "Uji"})
    assert r.status_code == 500
    with app.app_context():
        baris = fetch_all("SELECT diagnosa FROM kunjungan "
                          "WHERE id_kunjungan = 1")
    assert baris[0]["diagnosa"] == "ISPA"


def test_tidak_ada_hapus_kunjungan(app, klien):
    assert klien.post("/kunjungan/1/hapus").status_code == 404
    assert jumlah(app, "kunjungan") == 12


def test_mode_produksi_pakai_curdate(app, klien):
    app.config["TANGGAL_ACUAN"] = None
    hari = satu(app, "SELECT CURDATE() AS h")["h"]
    assert f'max="{hari.isoformat()}"' in teks(klien.get("/pasien/tambah"))
    assert klien.get("/dashboard").status_code == 200
