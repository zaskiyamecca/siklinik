-- =====================================================================
-- SiKlinik - Skema tabel inti dan data awal (db_klinik)
-- Sumber: dokumen "Latihan Soal Query SQL", Kasus 4. Disalin apa adanya;
-- struktur tabel inti TIDAK diubah.
-- PERHATIAN: skrip ini menghapus lalu membuat ulang db_klinik.
-- =====================================================================
DROP DATABASE IF EXISTS db_klinik;
CREATE DATABASE db_klinik;
USE db_klinik;

CREATE TABLE pasien (
  id_pasien CHAR(4) PRIMARY KEY,
  nama VARCHAR(50) NOT NULL,
  tgl_lahir DATE NOT NULL,
  jenis_kelamin ENUM('L','P') NOT NULL,
  alamat VARCHAR(100)
) ENGINE=InnoDB;

CREATE TABLE dokter (
  id_dokter CHAR(3) PRIMARY KEY,
  nama_dokter VARCHAR(50) NOT NULL,
  spesialis VARCHAR(30) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE kunjungan (
  id_kunjungan INT AUTO_INCREMENT PRIMARY KEY,
  id_pasien CHAR(4) NOT NULL,
  id_dokter CHAR(3) NOT NULL,
  tgl_kunjungan DATE NOT NULL,
  diagnosa VARCHAR(50),
  biaya DECIMAL(12,2) NOT NULL,
  FOREIGN KEY (id_pasien) REFERENCES pasien(id_pasien),
  FOREIGN KEY (id_dokter) REFERENCES dokter(id_dokter)
) ENGINE=InnoDB;

INSERT INTO pasien VALUES
('P001','Budi Santoso','1985-04-12','L','Jl. Pahlawan 10'),
('P002','Ani Suryani', '1958-09-03','P','Jl. Diponegoro 4'),
('P003','Raka Aditya', '2019-06-21','L','Jl. Sudirman 15'),
('P004','Sri Wahyuni', '1962-01-30','P','Jl. Gajah Mada 8'),
('P005','Kevin Halim', '1995-11-11','L','Jl. Ahmad Yani 22'),
('P006','Putri Ayu', '2021-03-08','P','Jl. Veteran 6');

INSERT INTO dokter VALUES
('D01','dr. Arif Hidayat', 'Umum'),
('D02','dr. Sinta Wulandari, Sp.A','Anak'),
('D03','dr. Teguh Prakoso, Sp.PD', 'Penyakit Dalam'),
('D04','dr. Laras Ayu, Sp.KK', 'Kulit');

INSERT INTO kunjungan
  (id_pasien, id_dokter, tgl_kunjungan, diagnosa, biaya) VALUES
('P001','D01','2026-02-10','ISPA', 150000),
('P001','D03','2026-05-18','Hipertensi', 350000),
('P001','D03','2026-08-22','Hipertensi', 350000),
('P001','D01','2026-10-05','Demam', 150000),
('P002','D03','2026-10-12','Diabetes Melitus', 400000),
('P003','D02','2026-10-14','ISPA', 200000),
('P004','D03','2026-10-20','Hipertensi', 350000),
('P005','D01','2026-10-28','Gastritis', 150000),
('P006','D02','2026-11-02','Demam', 200000),
('P003','D02','2026-11-06','Diare', 200000),
('P002','D03','2026-11-09','Diabetes Melitus', 400000),
('P005','D01','2026-11-11','ISPA', 150000);
