"""
Tugas Besar SubCLO-2 (Reasoning): Fuzzy Systems
Kasus 3 - Prioritas Perbaikan Jalan

Program ini mengimplementasikan Sistem Inferensi Fuzzy Takagi-Sugeno Orde-0
dengan metode defuzzification Weighted Average secara mandiri (from scratch)
tanpa menggunakan library fuzzy eksternal.

Alur 5 proses utama sesuai spesifikasi tugas:
1. baca_data       : Membaca 50 data ruas jalan dari file Excel input.
2. fuzzification   : Mengubah input numerik menjadi derajat keanggotaan (0..1).
3. inferensi       : Mengevaluasi 9 aturan IF-THEN dengan operator AND (min).
4. defuzzification : Menghitung skor prioritas (Weighted Average Sugeno).
5. simpan_output   : Menyimpan 10 ruas jalan prioritas tertinggi ke peringkat.xlsx.
"""

from pathlib import Path
from typing import Dict, List, Tuple
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side


# =============================================================================
# KONFIGURASI SISTEM FUZZY (SUGENO ORDE-0)
# =============================================================================

FILE_INPUT_DEFAULT = "perbaikan_jalan.xlsx"
FILE_OUTPUT_DEFAULT = "peringkat.xlsx"

# Nilai singleton output (skala urgensi 0-100, jarak merata +20 antar level)
SINGLETON_OUTPUT: Dict[str, float] = {
    "Sangat Rendah": 15.0,
    "Rendah": 35.0,
    "Sedang": 55.0,
    "Tinggi": 75.0,
    "Sangat Tinggi": 95.0,
}

# Batas fungsi keanggotaan input berdasarkan distribusi klaster data & overlap
# agar tidak ada blind spot (sum(mu) > 0) dan mencegah saturasi skor di zona atas.
BATAS_KERUSAKAN = {
    "Ringan": ("trapesium", (0.0, 0.0, 15.0, 45.0)),
    "Sedang": ("segitiga", (20.0, 50.0, 85.0)),
    "Parah": ("trapesium", (55.0, 90.0, 100.0, 100.0)),
}

BATAS_VOLUME = {
    "Sepi": ("trapesium", (0.0, 0.0, 2000.0, 6000.0)),
    "Sedang": ("segitiga", (2500.0, 7500.0, 18000.0)),
    "Padat": ("trapesium", (5000.0, 20000.0, 30000.0, 30000.0)),
}

# 9 Aturan IF-THEN (3x3), kebijakan asimetris memprioritaskan tingkat kerusakan
# selaras dengan aturan pemecah seri (tie-breaker) Kasus 3.
RULE_BASE: List[Tuple[str, str, str]] = [
    ("Ringan", "Sepi", "Sangat Rendah"),     # R1
    ("Ringan", "Sedang", "Sangat Rendah"),   # R2
    ("Ringan", "Padat", "Rendah"),           # R3
    ("Sedang", "Sepi", "Rendah"),            # R4
    ("Sedang", "Sedang", "Sedang"),          # R5
    ("Sedang", "Padat", "Sedang"),           # R6
    ("Parah", "Sepi", "Sedang"),             # R7
    ("Parah", "Sedang", "Tinggi"),           # R8
    ("Parah", "Padat", "Sangat Tinggi"),     # R9
]


# =============================================================================
# FUNGSI BANTU KURVA KEANGGOTAAN (MURNI PYTHON, TANPA LIBRARY FUZZY)
# =============================================================================

def trapesium(x: float, a: float, b: float, c: float, d: float) -> float:
    """
    Menghitung derajat keanggotaan fungsi trapesium pada titik x
    dengan parameter batas (a, b, c, d) di mana a <= b <= c <= d.
    Mendukung trapesium bahu kiri (a == b) dan bahu kanan (c == d).
    """
    if a == b and x <= b:
        return 1.0
    if c == d and x >= c:
        return 1.0
    if x <= a or x >= d:
        return 0.0
    if b <= x <= c:
        return 1.0
    if a < x < b:
        return (x - a) / (b - a)
    return (d - x) / (d - c)


def segitiga(x: float, a: float, b: float, c: float) -> float:
    """
    Menghitung derajat keanggotaan fungsi segitiga pada titik x
    dengan parameter batas (a, b, c) di mana a < b < c.
    """
    if x <= a or x >= c:
        return 0.0
    if x == b:
        return 1.0
    if a < x < b:
        return (x - a) / (b - a)
    return (c - x) / (c - b)


def _hitung_kurva(x: float, tipe: str, params: Tuple[float, ...]) -> float:
    """Memilih fungsi kurva yang sesuai (trapesium atau segitiga)."""
    if tipe == "trapesium":
        return trapesium(x, *params)
    if tipe == "segitiga":
        return segitiga(x, *params)
    raise ValueError(f"Tipe fungsi keanggotaan tidak dikenal: {tipe}")


# =============================================================================
# 1. MEMBACA DATA DARI FILE
# =============================================================================

def baca_data(filepath: str) -> List[Dict[str, object]]:
    """
    Membaca data ruas jalan dari file Excel (.xlsx).

    Validasi yang dilakukan:
    - Memastikan file tersedia.
    - Memastikan header minimal memuat 3 kolom (ID, Tingkat kerusakan, Volume).
    - Memastikan nilai kerusakan dan volume valid (numerik, non-negatif).

    Returns:
        List of dict berisi kunci: 'id', 'kerusakan', 'volume'.
    """
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"File input tidak ditemukan: {path.resolve()}")

    workbook = openpyxl.load_workbook(path, data_only=True)
    sheet = workbook.active
    rows = list(sheet.iter_rows(values_only=True))

    if len(rows) < 2:
        raise ValueError("File input kosong atau tidak memiliki baris data.")

    header = [str(col).strip() if col is not None else "" for col in rows[0]]
    if len(header) < 3:
        raise ValueError(f"Format kolom tidak lengkap. Ditemukan: {header}")

    data: List[Dict[str, object]] = []
    for idx, row in enumerate(rows[1:], start=2):
        # Lewati baris kosong di bagian bawah sheet (jika ada)
        if row is None or all(cell is None or str(cell).strip() == "" for cell in row[:3]):
            continue

        road_id = "" if row[0] is None else str(row[0]).strip()
        if not road_id:
            raise ValueError(f"ID kosong pada baris {idx}.")

        try:
            kerusakan = float(row[1])
            volume = float(row[2])
        except (TypeError, ValueError) as exc:
            raise ValueError(
                f"Nilai numerik tidak valid pada baris {idx} (ID={road_id}): {row[:3]}"
            ) from exc

        if kerusakan < 0 or kerusakan > 100:
            raise ValueError(
                f"Tingkat kerusakan harus di rentang 0-100% pada baris {idx} (ID={road_id})."
            )
        if volume < 0:
            raise ValueError(
                f"Volume lalu lintas tidak boleh negatif pada baris {idx} (ID={road_id})."
            )

        data.append({
            "id": road_id,
            "kerusakan": kerusakan,
            "volume": volume,
        })

    if not data:
        raise ValueError("Tidak ada data valid yang dapat diproses.")

    return data


# =============================================================================
# 2. FUZZIFICATION
# =============================================================================

def fuzzification(
    kerusakan: float, volume: float
) -> Tuple[Dict[str, float], Dict[str, float]]:
    """
    Mengubah nilai crisp (Tingkat kerusakan & Volume lalu lintas) menjadi
    derajat keanggotaan fuzzy [0.0, 1.0] untuk masing-masing nilai linguistik.

    Returns:
        Tuple (derajat_kerusakan, derajat_volume).
    """
    derajat_kerusakan = {
        label: _hitung_kurva(kerusakan, tipe, params)
        for label, (tipe, params) in BATAS_KERUSAKAN.items()
    }
    derajat_volume = {
        label: _hitung_kurva(volume, tipe, params)
        for label, (tipe, params) in BATAS_VOLUME.items()
    }
    return derajat_kerusakan, derajat_volume


# =============================================================================
# 3. INFERENSI
# =============================================================================

def inferensi(
    derajat_kerusakan: Dict[str, float],
    derajat_volume: Dict[str, float],
) -> List[Dict[str, object]]:
    """
    Mengevaluasi 9 aturan IF-THEN (Sugeno Orde-0) menggunakan operator AND = min.

    Hanya aturan dengan kekuatan tembak (alpha-predikat) > 0 yang dikembalikan
    sebagai aturan aktif.

    Returns:
        List of dict aturan aktif: {'rule', 'kerusakan', 'volume', 'label_output', 'alpha', 'z'}.
    """
    aturan_aktif: List[Dict[str, object]] = []

    for nomor, (label_ker, label_vol, label_out) in enumerate(RULE_BASE, start=1):
        mu_ker = derajat_kerusakan[label_ker]
        mu_vol = derajat_volume[label_vol]

        # Operator logika AND dalam inferensi fuzzy menggunakan nilai minimum
        alpha = min(mu_ker, mu_vol)

        if alpha > 0.0:
            aturan_aktif.append({
                "rule": f"R{nomor}",
                "kerusakan": label_ker,
                "volume": label_vol,
                "label_output": label_out,
                "alpha": alpha,
                "z": SINGLETON_OUTPUT[label_out],
            })

    return aturan_aktif


# =============================================================================
# 4. DEFUZZIFICATION (WEIGHTED AVERAGE SUGENO ORDE-0)
# =============================================================================

def defuzzification(aturan_aktif: List[Dict[str, object]]) -> float:
    """
    Menghitung skor prioritas crisp dengan metode Weighted Average Sugeno Orde-0:
        Skor = sum(alpha_i * z_i) / sum(alpha_i)

    Dilengkapi pengaman pembagian nol jika tidak ada aturan yang aktif.
    """
    total_bobot_kali_nilai = sum(
        float(rule["alpha"]) * float(rule["z"]) for rule in aturan_aktif
    )
    total_bobot = sum(float(rule["alpha"]) for rule in aturan_aktif)

    if total_bobot == 0.0:
        return 0.0

    return total_bobot_kali_nilai / total_bobot


# =============================================================================
# PEMROSESAN & PENGURUTAN PERINGKAT
# =============================================================================

def hitung_semua_prioritas(
    data: List[Dict[str, object]],
    top_n: int = 10,
) -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
    """
    Menjalankan pipeline lengkap (fuzzification -> inferensi -> defuzzification)
    untuk seluruh data, lalu mengurutkannya sesuai aturan Kasus 3:
    1. Skor prioritas terbesar.
    2. Jika skor sama: Tingkat kerusakan lebih besar.
    3. Jika masih sama: Volume lalu lintas lebih besar.
    """
    hasil: List[Dict[str, object]] = []

    for item in data:
        ker = float(item["kerusakan"])
        vol = float(item["volume"])

        deg_ker, deg_vol = fuzzification(ker, vol)
        aktif = inferensi(deg_ker, deg_vol)
        skor_eksak = defuzzification(aktif)
        skor_tampil = round(skor_eksak, 2)

        hasil.append({
            "id": item["id"],
            "kerusakan": ker,
            "volume": vol,
            "skor_eksak": skor_eksak,
            "skor": skor_tampil,
            "aturan_aktif": aktif,
        })

    # Pengurutan descending: skor (2 desimal agar konsisten dengan tampilan),
    # lalu tie-breaker Kasus 3: tingkat kerusakan terbesar, lalu volume terbesar.
    hasil.sort(
        key=lambda row: (-float(row["skor"]), -float(row["kerusakan"]), -float(row["volume"]))
    )

    for peringkat, row in enumerate(hasil, start=1):
        row["peringkat"] = peringkat

    return hasil, hasil[:top_n]


# =============================================================================
# 5. MENYIMPAN OUTPUT KE FILE EXCEL
# =============================================================================

def simpan_output(top10: List[Dict[str, object]], filepath: str) -> None:
    """
    Menyimpan 10 ruas jalan prioritas tertinggi ke file Excel (.xlsx)
    sesuai format kolom wajib pada spesifikasi Tugas Besar.
    """
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = "Peringkat Prioritas"

    headers = [
        "Peringkat",
        "ID",
        "Tingkat kerusakan (%)",
        "Volume lalu lintas (kendaraan/hari)",
        "Skor (hasil defuzzification)",
    ]
    sheet.append(headers)

    # Gaya tabel agar rapi dan mudah dibaca
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=11)
    zebra_fill = PatternFill(start_color="F2F6FA", end_color="F2F6FA", fill_type="solid")
    thin_side = Side(style="thin", color="BFBFBF")
    border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)

    for col_idx in range(1, len(headers) + 1):
        cell = sheet.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border

    sheet.row_dimensions[1].height = 28

    for row_idx, item in enumerate(top10, start=2):
        ker_val = int(item["kerusakan"]) if float(item["kerusakan"]).is_integer() else item["kerusakan"]
        vol_val = int(item["volume"]) if float(item["volume"]).is_integer() else item["volume"]

        values = [
            int(item["peringkat"]),
            item["id"],
            ker_val,
            vol_val,
            round(float(item["skor"]), 2),
        ]
        sheet.append(values)

        for col_idx in range(1, len(headers) + 1):
            cell = sheet.cell(row=row_idx, column=col_idx)
            cell.font = body_font
            cell.border = border
            if row_idx % 2 == 1:
                cell.fill = zebra_fill

            if col_idx in (1, 2):
                cell.alignment = Alignment(horizontal="center", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="right", vertical="center")

            if col_idx == 4:
                cell.number_format = "#,##0"
            elif col_idx == 5:
                cell.number_format = "0.00"

    # Atur lebar kolom agar seluruh teks terlihat jelas
    lebar_kolom = {
        "A": 12,
        "B": 10,
        "C": 24,
        "D": 36,
        "E": 28,
    }
    for col_letter, width in lebar_kolom.items():
        sheet.column_dimensions[col_letter].width = width

    workbook.save(filepath)


def tampilkan_peringkat(top10: List[Dict[str, object]]) -> None:
    """Menampilkan tabel 10 ruas jalan prioritas tertinggi ke konsol."""
    garis = "=" * 78
    print(garis)
    print("  HASIL 10 RUAS JALAN PRIORITAS PERBAIKAN TERTINGGI (FUZZY SUGENO ORDE-0)")
    print(garis)
    print(
        f"{'Peringkat':>9} | {'ID':^5} | {'Kerusakan (%)':>13} | "
        f"{'Volume (kend/hari)':>18} | {'Skor Prioritas':>14}"
    )
    print("-" * 78)
    for row in top10:
        print(
            f"{row['peringkat']:>9} | {row['id']:^5} | {row['kerusakan']:>13.0f} | "
            f"{row['volume']:>18,.0f} | {row['skor']:>14.2f}"
        )
    print(garis)


# =============================================================================
# TITIK MASUK UTAMA PROGRAM
# =============================================================================

def main() -> None:
    base_dir = Path(__file__).resolve().parent
    input_path = base_dir / FILE_INPUT_DEFAULT
    output_path = base_dir / FILE_OUTPUT_DEFAULT

    # 1. Membaca data dari file Excel
    data_jalan = baca_data(str(input_path))

    # 2-4. Fuzzification, Inferensi, Defuzzification & Pengurutan
    _, top10 = hitung_semua_prioritas(data_jalan, top_n=10)

    # 5. Menampilkan hasil & menyimpan ke peringkat.xlsx
    tampilkan_peringkat(top10)
    simpan_output(top10, str(output_path))
    print(f"Output berhasil disimpan ke: {output_path}")


if __name__ == "__main__":
    main()
