-- =====================================================================
-- SiKlinik - Objek tambahan (tidak mengubah struktur tabel inti)
--   1. users          : akun untuk login
--   2. log_kunjungan  : catatan waktu setiap koreksi data kunjungan
-- Akun TIDAK diisi di sini agar tidak ada kredensial di repositori.
-- Buat akun dengan:  python scripts/buat_user.py
-- =====================================================================
USE db_klinik;

CREATE TABLE IF NOT EXISTS users (
  id_user       INT AUTO_INCREMENT PRIMARY KEY,
  username      VARCHAR(50)  NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  nama_lengkap  VARCHAR(100) NOT NULL,
  peran         ENUM('petugas','kepala') NOT NULL DEFAULT 'petugas'
) ENGINE=InnoDB;

-- Data kunjungan tidak pernah dihapus; setiap koreksi dicatat di sini.
CREATE TABLE IF NOT EXISTS log_kunjungan (
  id_log       INT AUTO_INCREMENT PRIMARY KEY,
  id_kunjungan INT          NOT NULL,
  waktu        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  username     VARCHAR(50)  NOT NULL,
  alasan       VARCHAR(200) NOT NULL,
  perubahan    TEXT         NOT NULL,
  CONSTRAINT fk_log_kunjungan FOREIGN KEY (id_kunjungan)
    REFERENCES kunjungan (id_kunjungan)
) ENGINE=InnoDB;
