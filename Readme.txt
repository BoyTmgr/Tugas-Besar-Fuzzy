================================================================================
TUGAS BESAR SUBCLO-2 (REASONING): FUZZY SYSTEMS
Kasus 3 - Prioritas Perbaikan Jalan (Sugeno Orde-0 + Weighted Average)
================================================================================

1. DESKRIPSI PROGRAM
   Program ini menentukan 10 ruas jalan dengan skor prioritas perbaikan
   tertinggi dari 50 data ruas jalan pada `perbaikan_jalan.xlsx` menggunakan
   Sistem Inferensi Fuzzy Takagi-Sugeno Orde-0 dan metode defuzzification
   Weighted Average.

   Seluruh proses fuzzification, inferensi, dan defuzzification ditulis secara
   mandiri (from scratch) menggunakan Python tanpa library fuzzy eksternal.
   Library `openpyxl` hanya digunakan untuk membaca dan menulis file Excel.

2. STRUKTUR FILE PENTING
   - main.py                  : Program utama (5 fungsi wajib)
   - perbaikan_jalan.xlsx     : Dataset input (50 ruas jalan)
   - peringkat.xlsx           : File output 10 ruas prioritas tertinggi
   - test_fuzzy.py            : Pengujian otomatis (unittest)
   - visualisasi.py           : Generator 4 grafik PNG di folder grafik/
   - grafik/                  : Folder 4 grafik PNG untuk bahan laporan & PPT
   - requirements.txt         : Daftar dependensi Python
   - Readme.txt               : Panduan ini

3. PRASYARAT & INSTALASI DEPENDENSI
   Pastikan Python 3.10+ sudah terpasang. Disarankan menggunakan virtual
   environment (.venv):

   Windows (PowerShell):
     python -m venv .venv
     .\.venv\Scripts\pip install -r requirements.txt

   Linux / macOS:
     python3 -m venv .venv
     ./.venv/bin/pip install -r requirements.txt

   (Jika hanya menjalankan program utama `main.py`, dependensi minimalnya
   hanya `openpyxl`.)

4. CARA MENJALANKAN PROGRAM
   Pastikan file `perbaikan_jalan.xlsx` berada di folder yang sama dengan
   `main.py`, lalu jalankan:

   Windows (PowerShell):
     .\.venv\Scripts\python main.py

   Linux / macOS:
     ./.venv/bin/python main.py

   Output yang dihasilkan:
   - Tabel 10 ruas jalan prioritas tertinggi ditampilkan di terminal.
   - File `peringkat.xlsx` otomatis dibuat/diperbarui di folder yang sama.

5. PERINTAH TAMBAHAN (OPSIONAL)
   - Menjalankan unit test otomatis:
       .\.venv\Scripts\python -m unittest test_fuzzy.py -v
   - Membuat ulang 4 grafik PNG (folder grafik/):
       .\.venv\Scripts\python visualisasi.py

6. CATATAN SEBELUM PENGUMPULAN (.ZIP)
   Saat mengemas file menjadi `KELAS_KELOMPOK_NIM1_NIM2_NIM3_NIM4.zip`:
   - Sertakan: main.py, Readme.txt, peringkat.xlsx, Laporan PDF, Slide PPTX
     (boleh sertakan visualisasi.py, test_fuzzy.py, dan perbaikan_jalan.xlsx).
   - JANGAN menyertakan folder `.venv/` agar ukuran file .zip tetap kecil.
================================================================================
