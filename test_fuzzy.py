"""
Unit Test Otomatis untuk Sistem Fuzzy Prioritas Perbaikan Jalan (main.py).
Menggunakan modul bawaan Python (unittest) tanpa dependensi pengujian tambahan.
"""

from pathlib import Path
import tempfile
import unittest
import openpyxl

import main as fuzzy


class TestFungsiKeanggotaan(unittest.TestCase):
    """Menguji kebenaran rumus kurva trapesium dan segitiga."""

    def test_trapesium_bahu_kiri(self):
        # Ringan: (0, 0, 15, 45)
        self.assertEqual(fuzzy.trapesium(0, 0, 0, 15, 45), 1.0)
        self.assertEqual(fuzzy.trapesium(15, 0, 0, 15, 45), 1.0)
        self.assertAlmostEqual(fuzzy.trapesium(30, 0, 0, 15, 45), 0.5)
        self.assertEqual(fuzzy.trapesium(45, 0, 0, 15, 45), 0.0)
        self.assertEqual(fuzzy.trapesium(80, 0, 0, 15, 45), 0.0)

    def test_trapesium_bahu_kanan(self):
        # Parah: (55, 90, 100, 100)
        self.assertEqual(fuzzy.trapesium(55, 55, 90, 100, 100), 0.0)
        self.assertAlmostEqual(fuzzy.trapesium(77, 55, 90, 100, 100), 22 / 35)
        self.assertEqual(fuzzy.trapesium(90, 55, 90, 100, 100), 1.0)
        self.assertEqual(fuzzy.trapesium(100, 55, 90, 100, 100), 1.0)

    def test_segitiga(self):
        # Sedang: (20, 50, 85)
        self.assertEqual(fuzzy.segitiga(20, 20, 50, 85), 0.0)
        self.assertAlmostEqual(fuzzy.segitiga(35, 20, 50, 85), 0.5)
        self.assertEqual(fuzzy.segitiga(50, 20, 50, 85), 1.0)
        self.assertAlmostEqual(fuzzy.segitiga(77, 20, 50, 85), 8 / 35)
        self.assertEqual(fuzzy.segitiga(85, 20, 50, 85), 0.0)


class TestPipelineFuzzy(unittest.TestCase):
    """Menguji fuzzification, inferensi, defuzzification, dan tie-breaker."""

    def test_verifikasi_manual_J04(self):
        # J04: kerusakan=77%, volume=21360 -> Sedang=8/35, Parah=22/35, Padat=1.0
        # Skor = ((8/35)*55 + (22/35)*95) / (30/35) = 2530 / 30 = 84.3333...
        deg_ker, deg_vol = fuzzy.fuzzification(77, 21360)
        self.assertEqual(deg_ker["Ringan"], 0.0)
        self.assertAlmostEqual(deg_ker["Sedang"], 8 / 35)
        self.assertAlmostEqual(deg_ker["Parah"], 22 / 35)
        self.assertEqual(deg_vol["Padat"], 1.0)

        aktif = fuzzy.inferensi(deg_ker, deg_vol)
        self.assertEqual(len(aktif), 2)

        skor = fuzzy.defuzzification(aktif)
        self.assertAlmostEqual(skor, 2530 / 30, places=6)
        self.assertEqual(round(skor, 2), 84.33)

    def test_defuzzification_kosong_aman(self):
        self.assertEqual(fuzzy.defuzzification([]), 0.0)

    def test_tie_breaker_kasus_3(self):
        # Uji dua ruas identik skor: kerusakan lebih besar menang; lalu volume lebih besar menang
        sampel = [
            {"id": "A", "kerusakan": 84.0, "volume": 20270.0},  # skor 93.67
            {"id": "B", "kerusakan": 84.0, "volume": 20280.0},  # skor 93.67, volume lebih besar
            {"id": "C", "kerusakan": 95.0, "volume": 21000.0},  # skor 95.00
            {"id": "D", "kerusakan": 92.0, "volume": 25000.0},  # skor 95.00, kerusakan lebih kecil
        ]
        semua, _ = fuzzy.hitung_semua_prioritas(sampel, top_n=4)
        urutan_id = [r["id"] for r in semua]
        # C & D sama-sama 95.00 -> C menang karena kerusakan 95 > 92
        # B & A sama-sama 93.67 -> B menang karena kerusakan sama (84), volume 20280 > 20270
        self.assertEqual(urutan_id, ["C", "D", "B", "A"])

    def test_validasi_dataset_penuh_dan_output_excel(self):
        base_dir = Path(__file__).resolve().parent
        data = fuzzy.baca_data(str(base_dir / fuzzy.FILE_INPUT_DEFAULT))
        self.assertEqual(len(data), 50)

        semua, top10 = fuzzy.hitung_semua_prioritas(data, top_n=10)
        # Seluruh 50 data harus mengaktifkan minimal 1 rule (tidak ada blind spot)
        for row in semua:
            self.assertGreater(len(row["aturan_aktif"]), 0, f"Blind spot pada {row['id']}")
            self.assertGreater(row["skor"], 0.0)

        self.assertEqual(len(top10), 10)
        # Pastikan J09 berada di atas J12 (tie-breaker alami pada skor 93.67)
        ids = [r["id"] for r in top10]
        self.assertIn("J09", ids)
        self.assertIn("J12", ids)
        self.assertLess(ids.index("J09"), ids.index("J12"))

        # Uji simpan & baca ulang Excel output
        with tempfile.TemporaryDirectory() as tmpdir:
            out_file = Path(tmpdir) / "peringkat_test.xlsx"
            fuzzy.simpan_output(top10, str(out_file))
            wb = openpyxl.load_workbook(out_file)
            ws = wb.active
            rows = list(ws.iter_rows(values_only=True))
            self.assertEqual(len(rows), 11)  # 1 header + 10 data
            self.assertEqual(
                list(rows[0]),
                [
                    "Peringkat",
                    "ID",
                    "Tingkat kerusakan (%)",
                    "Volume lalu lintas (kendaraan/hari)",
                    "Skor (hasil defuzzification)",
                ],
            )
            self.assertEqual(rows[1][0], 1)
            self.assertEqual(rows[10][0], 10)


if __name__ == "__main__":
    unittest.main(verbosity=2)
