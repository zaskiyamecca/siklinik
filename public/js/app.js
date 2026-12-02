// Validasi sisi klien (server tetap memvalidasi ulang).
document.querySelectorAll('form.needs-validation').forEach((form) => {
  form.addEventListener('submit', (e) => {
    if (!form.checkValidity()) {
      e.preventDefault();
      form.classList.add('was-validated');
      form.querySelector(':invalid')?.focus();
    }
  });
});

// Filter dropdown langsung diterapkan.
document.querySelectorAll('[data-kirim-otomatis]').forEach((el) => {
  el.addEventListener('change', () => el.form.submit());
});

// Jendela konfirmasi hapus.
document.getElementById('modalHapus')?.addEventListener('show.bs.modal', (e) => {
  const tombol = e.relatedTarget;
  e.target.querySelector('form').action = tombol.dataset.url;
  e.target.querySelector('[data-nama]').textContent = tombol.dataset.nama;
});

// Saring daftar dokter menurut spesialis.
document.querySelectorAll('[data-saring]').forEach((saring) => {
  const target = document.querySelector(saring.dataset.saring);
  const semua = Array.from(target.options);
  saring.addEventListener('change', () => {
    const terpilih = target.value;
    const cocok = semua.filter((o) => !o.value || !saring.value || o.dataset.grup === saring.value);
    target.replaceChildren(...cocok);
    target.value = cocok.some((o) => o.value === terpilih) ? terpilih : '';
  });
});

document.querySelector('[data-cetak]')?.addEventListener('click', () => window.print());

// Paginasi untuk tabel ringkasan/laporan dan linimasa yang lebih dari 10 baris.
document.querySelectorAll('[data-paginasi]').forEach((wadah) => {
  const per = Number(wadah.dataset.paginasi);
  const baris = Array.from(wadah.querySelectorAll(wadah.tagName === 'TABLE' ? 'tbody > tr' : ':scope > li'));
  if (baris.length <= per) return;
  const jumlah = Math.ceil(baris.length / per);
  let hal = 1;
  const nav = document.createElement('div');
  nav.className = 'd-flex justify-content-end align-items-center gap-2 mt-2 small';
  const tombol = (teks, geser) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'btn btn-sm btn-outline-secondary';
    b.textContent = teks;
    b.addEventListener('click', () => { hal += geser; tampil(); });
    return b;
  };
  const mundur = tombol('‹ Sebelumnya', -1);
  const maju = tombol('Berikutnya ›', 1);
  const info = document.createElement('span');
  const tampil = () => {
    baris.forEach((el, i) => { el.hidden = Math.floor(i / per) !== hal - 1; });
    info.textContent = `Halaman ${hal} dari ${jumlah}`;
    mundur.disabled = hal === 1;
    maju.disabled = hal === jumlah;
  };
  nav.append(mundur, info, maju);
  wadah.after(nav);
  tampil();
});
