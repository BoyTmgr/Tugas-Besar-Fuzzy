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


def plot_mf_kerusakan(output_dir: Path) -> Path:
    xs = [i * 0.5 for i in range(201)]  # 0.0 .. 100.0
    y_ringan = [fuzzy.trapesium(x, 0, 0, 15, 45) for x in xs]
    y_sedang = [fuzzy.segitiga(x, 20, 50, 85) for x in xs]
    y_parah = [fuzzy.trapesium(x, 55, 90, 100, 100) for x in xs]

    fig, ax = plt.subplots(figsize=(8.2, 4.3))
    ax.plot(xs, y_ringan, label="Ringan — Trapesium (0, 0, 15, 45)", color=WARNA_PALET["hijau"], lw=2.4)
    ax.fill_between(xs, y_ringan, alpha=0.10, color=WARNA_PALET["hijau"])

    ax.plot(xs, y_sedang, label="Sedang — Segitiga (20, 50, 85)", color=WARNA_PALET["oranye"], lw=2.4)
    ax.fill_between(xs, y_sedang, alpha=0.10, color=WARNA_PALET["oranye"])

    ax.plot(xs, y_parah, label="Parah — Trapesium (55, 90, 100, 100)", color=WARNA_PALET["merah"], lw=2.4)
    ax.fill_between(xs, y_parah, alpha=0.10, color=WARNA_PALET["merah"])

    # Penanda contoh J04 (kerusakan = 77%)
    x_j04 = 77.0
    mu_sed = fuzzy.segitiga(x_j04, 20, 50, 85)
    mu_par = fuzzy.trapesium(x_j04, 55, 90, 100, 100)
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
    y_sepi = [fuzzy.trapesium(x, 0, 0, 2000, 6000) for x in xs]
    y_sedang = [fuzzy.segitiga(x, 2500, 7500, 18000) for x in xs]
    y_padat = [fuzzy.trapesium(x, 5000, 20000, 30000, 30000) for x in xs]

    fig, ax = plt.subplots(figsize=(8.2, 4.3))
    ax.plot(xs, y_sepi, label="Sepi — Trapesium (0, 0, 2.000, 6.000)", color=WARNA_PALET["hijau"], lw=2.4)
    ax.fill_between(xs, y_sepi, alpha=0.10, color=WARNA_PALET["hijau"])

    ax.plot(xs, y_sedang, label="Sedang — Segitiga (2.500, 7.500, 18.000)", color=WARNA_PALET["oranye"], lw=2.4)
    ax.fill_between(xs, y_sedang, alpha=0.10, color=WARNA_PALET["oranye"])

    ax.plot(xs, y_padat, label="Padat — Trapesium (5.000, 20.000, 30.000, 30.000)", color=WARNA_PALET["merah"], lw=2.4)
    ax.fill_between(xs, y_padat, alpha=0.10, color=WARNA_PALET["merah"])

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
