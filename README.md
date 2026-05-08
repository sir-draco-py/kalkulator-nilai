# 📊 Kalkulator Nilai Rapor

Aplikasi desktop untuk manajemen dan kalkulasi nilai rapor siswa, dibangun dengan Python.

![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=flat&logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-orange?style=flat)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?style=flat&logo=sqlite)
![Matplotlib](https://img.shields.io/badge/Chart-Matplotlib-11557c?style=flat)

---

## ✨ Fitur

- **Manajemen Siswa** — Tambah, edit, dan hapus data siswa (nama, kelas, NISN)
- **Input Nilai** — Input nilai per mata pelajaran dengan kalkulasi predikat otomatis (A–E)
- **Simpan ke Database** — Data nilai tersimpan secara persisten menggunakan SQLite
- **Grafik Nilai** — Visualisasi bar chart per semester menggunakan Matplotlib
- **Riwayat Semester** — Lihat histori nilai dari semua semester
- **Export CSV** — Export data rapor ke file `.csv`
- **Dark / Light Mode** — Dukungan tema gelap dan terang

---

## 🚀 Cara Menjalankan

### 1. Clone repositori
```bash
git clone https://github.com/username/kalkulator-nilai-rapor.git
cd kalkulator-nilai-rapor
```

### 2. Install dependensi
```bash
pip install matplotlib
```
> `tkinter` dan `sqlite3` sudah built-in di Python standar.

### 3. Jalankan aplikasi
```bash
python nilai_rapor.py
```

---

## 🛠️ Tech Stack

| Komponen   | Teknologi        |
|------------|-----------------|
| GUI        | Tkinter          |
| Database   | SQLite3          |
| Chart      | Matplotlib       |
| Bahasa     | Python 3.8+      |

---

## 📁 Struktur Project

```
kalkulator-nilai-rapor/
├── nilai_rapor.py      # File utama aplikasi
├── rapor_data.db       # Database SQLite (dibuat otomatis)
└── README.md
```

---

## 📐 Sistem Predikat

| Nilai     | Predikat | Keterangan     |
|-----------|----------|----------------|
| 90 – 100  | A        | Sangat Baik    |
| 80 – 89   | B        | Baik           |
| 70 – 79   | C        | Cukup          |
| 60 – 69   | D        | Kurang         |
| 0 – 59    | E        | Sangat Kurang  |

---

## 👨‍💻 Author

**Faizal** — SMK Negeri 2 Klaten, XI PPLG A

---

## 📄 License

MIT License
