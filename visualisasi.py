"""
Skrip Visualisasi Sistem Fuzzy Prioritas Perbaikan Jalan (Kasus 3).

Menghasilkan 4 gambar PNG resolusi tinggi (300 DPI) di folder `grafik/`
untuk keperluan Laporan Tugas Besar dan Slide Presentasi:
1. mf_kerusakan.png     : Fungsi keanggotaan input Tingkat Kerusakan (%)
2. mf_volume.png        : Fungsi keanggotaan input Volume Lalu Lintas
3. mf_output_sugeno.png : Fungsi keanggotaan output Singleton Sugeno Orde-0
4. top10_prioritas.png  : Peringkat 10 ruas jalan prioritas tertinggi
"""

from pathlib import Path
import matplotlib

matplotlib.use("Agg")  # Backend non-interaktif agar aman di terminal/headless
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

import main as fuzzy


WARNA_PALET = {
    "biru_tua": "#1F4E78",
    "biru": "#2E75B6",
    "hijau": "#2E8B57",
    "oranye": "#D97706",
    "merah": "#C0392B",
    "ungu": "#6C3483",
    "abu": "#5D6D7E",
}


def _siapkan_gaya() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.edgecolor": "#CCCCCC",
        "axes.linewidth": 0.9,
        "grid.color": "#E5E7EB",
        "grid.linestyle": "--",
        "grid.linewidth": 0.7,
    })


def _evaluasi_kurva(xs: list, tipe: str, params: tuple) -> list:
    """Mengevaluasi kurva keanggotaan langsung memakai fungsi publik dari main.py."""
    if tipe == "trapesium":
        return [fuzzy.trapesium(x, *params) for x in xs]
    if tipe == "segitiga":
        return [fuzzy.segitiga(x, *params) for x in xs]
    raise ValueError(f"Tipe kurva tidak dikenal: {tipe}")


def _format_label_mf(nama: str, tipe: str, params: tuple, pakai_ribuan: bool = False) -> str:
    """Membentuk label legenda otomatis dari parameter di main.py."""
    nama_tipe = "Trapesium" if tipe == "trapesium" else "Segitiga"
    if pakai_ribuan:
        angka = ", ".join(f"{int(p):,}".replace(",", ".") for p in params)
    else:
        angka = ", ".join(f"{int(p)}" if float(p).is_integer() else f"{p:g}" for p in params)
    return f"{nama} — {nama_tipe} ({angka})"


def plot_mf_kerusakan(output_dir: Path) -> Path:
    xs = [i * 0.5 for i in range(201)]  # 0.0 .. 100.0
    warna_label = {
        "Ringan": WARNA_PALET["hijau"],
        "Sedang": WARNA_PALET["oranye"],
        "Parah": WARNA_PALET["merah"],
    }

    fig, ax = plt.subplots(figsize=(8.2, 4.3))
    for label, (tipe, params) in fuzzy.BATAS_KERUSAKAN.items():
        ys = _evaluasi_kurva(xs, tipe, params)
        col = warna_label[label]
        ax.plot(xs, ys, label=_format_label_mf(label, tipe, params), color=col, lw=2.4)
        ax.fill_between(xs, ys, alpha=0.10, color=col)

    # Penanda contoh J04 (kerusakan = 77%) dihitung langsung lewat fuzzification()
    x_j04 = 77.0
    deg_ker_j04, _ = fuzzy.fuzzification(x_j04, 0.0)
    mu_sed = deg_ker_j04["Sedang"]
    mu_par = deg_ker_j04["Parah"]
    ax.axvline(x_j04, color=WARNA_PALET["biru_tua"], linestyle=":", lw=1.4, alpha=0.8)
    ax.scatter([x_j04, x_j04], [mu_sed, mu_par], color=WARNA_PALET["biru_tua"], zorder=5, s=42)
    ax.annotate(
        f"Contoh J04 (77%)\nμ_Parah = {mu_par:.2f}",
        xy=(x_j04, mu_par),
        xytext=(58.5, 0.78),
        fontsize=8.5,
        color=WARNA_PALET["biru_tua"],
        arrowprops=dict(arrowstyle="->", color=WARNA_PALET["biru_tua"], lw=1.0),
        bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="#D0D7DE"),
    )
    ax.annotate(
        f"μ_Sedang = {mu_sed:.2f}",
        xy=(x_j04, mu_sed),
        xytext=(81.5, 0.28),
        fontsize=8.5,
        color=WARNA_PALET["biru_tua"],
        arrowprops=dict(arrowstyle="->", color=WARNA_PALET["biru_tua"], lw=1.0),
        bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="#D0D7DE"),
    )

    ax.set_title("Fungsi Keanggotaan Input: Tingkat Kerusakan Jalan (%)", fontsize=12, fontweight="bold", pad=12)
    ax.set_xlabel("Tingkat Kerusakan (%)", fontsize=10.5)
    ax.set_ylabel("Derajat Keanggotaan (μ)", fontsize=10.5)
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.04, 1.14)
    ax.set_xticks([0, 15, 20, 45, 50, 55, 77, 85, 90, 100])
    ax.grid(True)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=3, frameon=False, fontsize=8.8)

    out_path = output_dir / "mf_kerusakan.png"
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out_path


def plot_mf_volume(output_dir: Path) -> Path:
    xs = [i * 100.0 for i in range(301)]  # 0 .. 30.000
    warna_label = {
        "Sepi": WARNA_PALET["hijau"],
        "Sedang": WARNA_PALET["oranye"],
        "Padat": WARNA_PALET["merah"],
    }

    fig, ax = plt.subplots(figsize=(8.2, 4.3))
    for label, (tipe, params) in fuzzy.BATAS_VOLUME.items():
        ys = _evaluasi_kurva(xs, tipe, params)
        col = warna_label[label]
        ax.plot(
            xs,
            ys,
            label=_format_label_mf(label, tipe, params, pakai_ribuan=True),
            color=col,
            lw=2.4,
        )
        ax.fill_between(xs, ys, alpha=0.10, color=col)

    ax.set_title("Fungsi Keanggotaan Input: Volume Lalu Lintas (kendaraan/hari)", fontsize=12, fontweight="bold", pad=12)
    ax.set_xlabel("Volume Lalu Lintas (kendaraan/hari)", fontsize=10.5)
    ax.set_ylabel("Derajat Keanggotaan (μ)", fontsize=10.5)
    ax.set_xlim(0, 30000)
    ax.set_ylim(-0.04, 1.14)
    ax.set_xticks([0, 2000, 5000, 7500, 12000, 18000, 20000, 25000, 30000])
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"{int(v):,}".replace(",", ".")))
    plt.setp(ax.get_xticklabels(), rotation=20, ha="right", fontsize=8.8)
    ax.grid(True)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.20), ncol=2, frameon=False, fontsize=8.8)

    out_path = output_dir / "mf_volume.png"
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out_path


def plot_mf_output_sugeno(output_dir: Path) -> Path:
    labels = list(fuzzy.SINGLETON_OUTPUT.keys())
    values = list(fuzzy.SINGLETON_OUTPUT.values())
    colors = [
        WARNA_PALET["hijau"],
        "#52B788",
        WARNA_PALET["oranye"],
        "#E67E22",
        WARNA_PALET["merah"],
    ]

    fig, ax = plt.subplots(figsize=(8.0, 4.0))
    for label, val, col in zip(labels, values, colors):
        ax.vlines(val, 0, 1.0, colors=col, lw=3.5)
        ax.scatter([val], [1.0], color=col, s=80, zorder=5)
        ax.text(
            val,
            1.05,
            f"{label}\n(z = {int(val)})",
            ha="center",
            va="bottom",
            fontsize=9.2,
            fontweight="bold",
            color=col,
        )

    ax.set_title("Fungsi Keanggotaan Output: Singleton Sugeno Orde-0", fontsize=12, fontweight="bold", pad=16)
    ax.set_xlabel("Nilai Skor Prioritas (z)", fontsize=10.5)
    ax.set_ylabel("Derajat Keanggotaan (μ)", fontsize=10.5)
    ax.set_xlim(0, 105)
    ax.set_ylim(0, 1.28)
    ax.set_xticks([0, 15, 35, 55, 75, 95, 100])
    ax.grid(True, axis="y")

    out_path = output_dir / "mf_output_sugeno.png"
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out_path


def plot_top10_prioritas(output_dir: Path, top10: list) -> Path:
    # Urut terbalik agar peringkat #1 tampil di paling atas
    ordered = list(reversed(top10))
    labels = [
        f"#{r['peringkat']}  {r['id']}  ({int(r['kerusakan'])}%, {int(r['volume']):,} kend/hari)".replace(
            f"{int(r['volume']):,}", f"{int(r['volume']):,}".replace(",", ".")
        )
        for r in ordered
    ]
    scores = [float(r["skor"]) for r in ordered]
    bar_colors = [
        WARNA_PALET["merah"] if r["peringkat"] <= 5 else WARNA_PALET["biru"]
        for r in ordered
    ]

    fig, ax = plt.subplots(figsize=(9.2, 5.2))
    bars = ax.barh(labels, scores, color=bar_colors, height=0.66, edgecolor="white")

    for bar, r in zip(bars, ordered):
        catatan = "  (tie-breaker)" if r["id"] in ("J09", "J12") else ""
        ax.text(
            bar.get_width() + 1.0,
            bar.get_y() + bar.get_height() / 2,
            f"{r['skor']:.2f}{catatan}",
            va="center",
            ha="left",
            fontsize=9.2,
            fontweight="bold",
            color="#222222",
        )

    ax.set_title("10 Ruas Jalan Prioritas Perbaikan Tertinggi (Sugeno Orde-0)", fontsize=12, fontweight="bold", pad=12)
    ax.set_xlabel("Skor Prioritas (Hasil Defuzzification)", fontsize=10.5)
    ax.set_xlim(0, 122)
    ax.grid(True, axis="x")
    ax.set_axisbelow(True)

    # Legenda diletakkan di bawah grafik agar tidak menutupi batang atau angka skor
    from matplotlib.patches import Patch
    legend_handles = [
        Patch(facecolor=WARNA_PALET["merah"], label="Peringkat 1–5: Kritis (Parah + Padat)"),
        Patch(facecolor=WARNA_PALET["biru"], label="Peringkat 6–10: Prioritas Tinggi (Parah + Sedang)"),
    ]
    ax.legend(
        handles=legend_handles,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.14),
        ncol=2,
        frameon=False,
        fontsize=9.0,
    )

    out_path = output_dir / "top10_prioritas.png"
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out_path


def main() -> None:
    _siapkan_gaya()
    base_dir = Path(__file__).resolve().parent
    output_dir = base_dir / "grafik"
    output_dir.mkdir(exist_ok=True)

    data = fuzzy.baca_data(str(base_dir / fuzzy.FILE_INPUT_DEFAULT))
    _, top10 = fuzzy.hitung_semua_prioritas(data, top_n=10)

    files = [
        plot_mf_kerusakan(output_dir),
        plot_mf_volume(output_dir),
        plot_mf_output_sugeno(output_dir),
        plot_top10_prioritas(output_dir, top10),
    ]
    print("Grafik berhasil dibuat:")
    for f in files:
        print(f" - {f}")


if __name__ == "__main__":
    main()
