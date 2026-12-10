# Desain Sistem Fuzzy: Prioritas Perbaikan Jalan (Kasus 3)

**Tanggal:** 10 Desember 2026  
**Mata Kuliah:** Kecerdasan Buatan — Tugas Besar SubCLO-2 (Reasoning): Fuzzy Systems  
**Semester:** Ganjil 2026/2027 — S1 Data Science  
**Dataset:** `perbaikan_jalan.xlsx` (50 ruas jalan, `J01`–`J50`)  
**Target Output:** 10 ruas jalan dengan skor prioritas tertinggi (`peringkat.xlsx`)

---

## 1. Tujuan & Batasan

Membangun sistem berbasis *Fuzzy Logic* menggunakan Python (*from scratch*, tanpa library fuzzy seperti `scikit-fuzzy` atau `simpful`) untuk memilih 10 dari 50 ruas jalan dengan skor prioritas perbaikan tertinggi secara konsisten dan dapat dijelaskan.

**Batasan wajib dari spesifikasi tugas:**
- Seluruh proses *fuzzification*, *inferensi*, dan *defuzzification* ditulis mandiri di Python.
- Library untuk baca/tulis Excel (`openpyxl`) dan visualisasi (`matplotlib`) diperbolehkan.
- 5 proses utama dipisahkan menjadi fungsi tersendiri: baca data, fuzzification, inferensi, defuzzification, dan simpan output.
- Aturan pemecah seri (*tie-breaker*) Kasus 3: jika skor sama, utamakan **Tingkat kerusakan lebih besar**, lalu **Volume lalu lintas lebih besar**.
- Kepatuhan **Level AI-4**: prompt AI, output AI, dan evaluasi kritis dilampirkan pada laporan.

---

## 2. Profil Data (`perbaikan_jalan.xlsx`)

- **Jumlah data:** 50 ruas jalan (`J01`–`J50`)
- **`Tingkat kerusakan (%)`:** min `9`, Q1 `24`, median `44`, Q3 `81`, max `91` — membentuk 3 klaster alami (`9–28%`, `35–59%`, `67–91%`).
- **`Volume lalu lintas (kendaraan/hari)`:** min `430`, Q1 `2.950`, median `4.500`, Q3 `7.650`, max `24.960` — distribusi miring ke kanan (*right-skewed*) dengan 3 klaster alami (`430–3.040`, `3.280–8.760`, dan lonjakan ke `13.260–24.960`).

---

## 3. Desain Sistem Fuzzy (Sugeno Orde-0)

### 3.1 Metode Inferensi & Defuzzification
- **Model Inferensi:** Takagi–Sugeno Orde-0 dengan operator konjungsi `AND = min(μ_kerusakan, μ_volume)`.
- **Metode Defuzzification:** *Weighted Average*:
  $$\text{Skor} = \frac{\sum_{i=1}^{9} (\alpha_i \cdot z_i)}{\sum_{i=1}^{9} \alpha_i}$$
- **Alasan pemilihan:** Perhitungan eksak (tanpa error diskritisasi), transparan untuk verifikasi manual saat presentasi/tanya-jawab, dan implementasi *from scratch* bersih.

### 3.2 Variabel Linguistik & Fungsi Keanggotaan Input

Batas kurva dipilih berdasarkan 3 prinsip: (1) mengikuti klaster alami & kuartil data, (2) *overlap* penuh agar tidak ada *blind spot* ($\sum \mu > 0$ untuk seluruh domain), dan (3) *overlap* lebar di zona atas agar 2–4 aturan aktif bersamaan sehingga menghindari saturasi skor kembar pada Sugeno Orde-0.

**Input 1: Tingkat Kerusakan (%) — Domain `[0, 100]`**
| Nilai Linguistik | Bentuk Kurva | Parameter `(a, b, c[, d])` | Keterangan |
|---|---|---|---|
| `Ringan` | Trapesium bahu kiri | `(0, 0, 15, 45)` | Penuh `1.0` di `0–15%`, turun linear ke `0` di `45%` |
| `Sedang` | Segitiga | `(20, 50, 85)` | Naik `20→50%`, puncak `1.0` di `50%`, turun `50→85%` |
| `Parah` | Trapesium bahu kanan | `(55, 90, 100, 100)` | Naik `55→90%`, penuh `1.0` di `90–100%` |

**Input 2: Volume Lalu Lintas (kendaraan/hari) — Domain `[0, 30.000]`**
| Nilai Linguistik | Bentuk Kurva | Parameter `(a, b, c[, d])` | Keterangan |
|---|---|---|---|
| `Sepi` | Trapesium bahu kiri | `(0, 0, 2000, 6000)` | Penuh `1.0` di `0–2.000`, turun linear ke `0` di `6.000` |
| `Sedang` | Segitiga | `(2500, 7500, 18000)` | Naik `2.500→7.500`, puncak `1.0` di `7.500`, turun `7.500→18.000` |
| `Padat` | Trapesium bahu kanan | `(5000, 20000, 30000, 30000)` | Naik `5.000→20.000`, penuh `1.0` di `20.000–30.000` |

### 3.3 Fungsi Keanggotaan Output (Singleton Sugeno Orde-0)
Skala `0–100` dengan 5 level berjarak seragam `+20`:
- `Sangat Rendah` = `15`
- `Rendah` = `35`
- `Sedang` = `55`
- `Tinggi` = `75`
- `Sangat Tinggi` = `95`

### 3.4 Aturan Inferensi (9 Rule IF–THEN — Asimetris, Prioritas Kerusakan)
Kebijakan *rule base* bersifat asimetris (mengutamakan tingkat kerusakan dibandingkan volume, selaras dengan aturan *tie-breaker* pada spesifikasi Kasus 3) dan bersifat monoton tidak menurun.

| No | IF Tingkat Kerusakan | AND Volume Lalu Lintas | THEN Prioritas (Singleton) |
|---|---|---|---|
| R1 | Ringan | Sepi | Sangat Rendah (`15`) |
| R2 | Ringan | Sedang | Sangat Rendah (`15`) |
| R3 | Ringan | Padat | Rendah (`35`) |
| R4 | Sedang | Sepi | Rendah (`35`) |
| R5 | Sedang | Sedang | Sedang (`55`) |
| R6 | Sedang | Padat | Sedang (`55`) |
| R7 | Parah | Sepi | Sedang (`55`) |
| R8 | Parah | Sedang | Tinggi (`75`) |
| R9 | Parah | Padat | Sangat Tinggi (`95`) |

---

## 4. Arsitektur Program & Deliverable

```text
tubes ai/
├── main.py                              # Program utama (5 fungsi wajib + tampil & simpan Top 10)
├── visualisasi.py                       # Generator 4 grafik PNG resolusi tinggi
├── test_fuzzy.py                        # Pengujian otomatis (unittest)
├── generate_laporan.py                  # Generator Laporan PDF (editable)
├── generate_ppt.py                      # Generator Slide PPTX 16:9 dengan ruang identitas/tim
├── Readme.txt                           # Panduan instalasi & cara menjalankan program
├── perbaikan_jalan.xlsx                 # Dataset input (50 ruas jalan)
├── peringkat.xlsx                       # Output 10 ruas prioritas tertinggi
├── grafik/
│   ├── mf_kerusakan.png
│   ├── mf_volume.png
│   ├── mf_output_sugeno.png
│   └── top10_prioritas.png
├── Laporan_Tugas_Besar_Fuzzy.pdf        # Laporan lengkap sesuai poin (d) + Lampiran AI-4
├── Presentasi_Tugas_Besar_Fuzzy.pptx    # Kerangka slide 16:9 dengan ruang untuk tim PPT
└── docs/plans/
    └── 2026-12-10-fuzzy-prioritas-perbaikan-jalan-design.md
```

### 4.1 5 Fungsi Wajib di `main.py`
1. `baca_data(filepath)` — membaca `perbaikan_jalan.xlsx` dengan `openpyxl`, memvalidasi header & nilai numerik.
2. `fuzzification(kerusakan, volume)` — menghitung derajat keanggotaan memakai helper murni `trapesium()` dan `segitiga()`.
3. `inferensi(derajat_kerusakan, derajat_volume)` — mengevaluasi 9 aturan IF–THEN menggunakan `min(...)` dan mengembalikan aturan aktif `(alpha, z_singleton)`.
4. `defuzzification(aturan_aktif)` — menghitung *weighted average* dengan proteksi $\sum \alpha_i = 0$.
5. `simpan_output(top10, filepath)` — menyimpan 10 data terbaik ke `peringkat.xlsx` dengan 5 kolom wajib (`Peringkat`, `ID`, `Tingkat kerusakan (%)`, `Volume lalu lintas (kendaraan/hari)`, `Skor (hasil defuzzification)`).

### 4.2 Pengurutan & Error Handling
- Pengurutan menggunakan kunci `(-round(skor, 6), -kerusakan, -volume)` agar konsisten dengan aturan *tie-breaker* Kasus 3 (termasuk mendemonstrasikan kasus skor kembar alami `J09` vs `J12` pada skor `93.67`).
- Penanganan galat mencakup: file input tidak ditemukan, header/kolom tidak lengkap, nilai non-numerik/kosong, serta proteksi pembagian nol pada defuzzification.

### 4.3 Strategi Verifikasi (`test_fuzzy.py`)
1. Uji nilai batas dan nilai tengah fungsi `trapesium()` dan `segitiga()`.
2. Uji validasi perhitungan manual pada ruas `J04` (`kerusakan=77%`, `volume=21.360` → `skor=84.33`).
3. Uji aturan *tie-breaker* (skor sama → kerusakan lebih besar menang → volume lebih besar menang, termasuk kasus `J09` vs `J12`).
4. Uji integritas seluruh 50 data (tidak ada $\sum \alpha_i = 0$) dan validasi format `peringkat.xlsx` (10 baris data, 5 kolom sesuai spesifikasi).

### 4.4 Laporan & Slide Presentasi
- **Laporan (`Laporan_Tugas_Besar_Fuzzy.pdf`):** mencakup deskripsi masalah, seluruh desain fuzzy + 4 grafik, output Top 10 + hitung manual `J04` + analisis skor kembar `J09` & `J12`, tabel peran anggota dengan `[Placeholder]`, serta Lampiran AI-4 (ringkasan prompt, output, dan evaluasi kritis).
- **Slide (`Presentasi_Tugas_Besar_Fuzzy.pptx`):** format 16:9 dengan ruang siap isi untuk anggota tim yang mengerjakan PPT (identitas kelompok/kelas/fakultas, uraian masalah, desain & grafik, hasil Top 10 & analisis).
