#!/usr/bin/env python3
# Generador de graficos para el Experimento 2 (Arquitectura Superescalar: Ancho vs ROB).

import csv
from pathlib import Path
import matplotlib.pyplot as plt


def load_e2_data(csv_path):
    data = {}
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if not row.get("issue_width") or not row.get("rob_entries"):
                continue
            impl = row.get("impl", "scalar")
            n = int(row.get("N", 128))
            w = int(row["issue_width"])
            rob = int(row["rob_entries"])
            data[(impl, n, w, rob)] = {
                "ipc": float(row["ipc"]),
                "cycles": float(row["num_cycles"]) / 1e6,
                "rob_full": int(row["rob_full_events"]) / 1e6,
                "lsq_full": int(row["lsq_full_events"]),
                "iq_full": int(row["iq_full_events"]),
            }
    return data


def main():
    project_dir = Path(__file__).resolve().parent.parent
    csv_path = project_dir / "results" / "e2.csv"
    figures_dir = project_dir / "report" / "figures"
    figures_dir.mkdir(parents=True, exist_ok=True)
    out_path = figures_dir / "e2_superscalar.png"

    data = load_e2_data(csv_path)
    widths = [1, 2, 4, 8]
    robs = [32, 64, 192]
    colors = {32: "#b3261e", 64: "#c98a00", 192: "#1f7a4d"}
    markers = {32: "o", 64: "s", 192: "^"}

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.0))

    for rob in robs:
        ipcs_128 = [data[("scalar_unroll", 128, w, rob)]["ipc"] for w in widths]
        ax1.plot(
            widths, ipcs_128,
            marker=markers[rob], color=colors[rob],
            linewidth=2.2, markersize=7,
            label=f"Unroll N=128 (ROB={rob})"
        )
        for w, val in zip(widths, ipcs_128):
            offset_y = 6 if rob == 192 else (-14 if rob == 32 else 4)
            ax1.annotate(
                f"{val:.2f}",
                xy=(w, val), xytext=(0, offset_y),
                textcoords="offset points", ha="center", fontsize=8.5
            )

    ipcs_64_r192 = [data[("scalar_unroll", 64, w, 192)]["ipc"] for w in widths]
    ax1.plot(widths, ipcs_64_r192, marker="D", color="#2350b8", linestyle="--",
             linewidth=1.8, markersize=6, label="Unroll N=64 (ROB=192)")
    for w, val in zip(widths, ipcs_64_r192):
        if w in (2, 4, 8):
            ax1.annotate(f"{val:.2f}", xy=(w, val), xytext=(0, 6),
                         textcoords="offset points", ha="center", fontsize=8, color="#2350b8")

    ipcs_base = [data[("scalar", 128, w, 192)]["ipc"] for w in widths]
    ax1.plot(widths, ipcs_base, marker="x", color="#56646f", linestyle=":",
             linewidth=2.0, markersize=7, label="Escalar base N=128 (ROB=192, ~0.88)")

    ax1.set_title("E2: Escalabilidad de IPC vs. Ancho y ROB (N=64 y N=128)")
    ax1.set_xlabel("Ancho del Pipeline Superescalar (W = fetch/decode/rename/issue/commit)")
    ax1.set_ylabel("IPC en la ROI (Instrucciones / Ciclo)")
    ax1.set_xticks(widths)
    ax1.set_ylim(0.70, 3.10)
    ax1.grid(True, linestyle="--", alpha=0.5)
    ax1.legend(loc="upper left", fontsize=8)

    x = range(len(widths))
    bar_w = 0.25
    b_rob32 = [data[("scalar_unroll", 128, w, 32)]["rob_full"] for w in widths]
    b_rob64 = [data[("scalar_unroll", 128, w, 64)]["rob_full"] for w in widths]
    b_rob192 = [data[("scalar_unroll", 128, w, 192)]["rob_full"] for w in widths]

    ax2.bar([i - bar_w for i in x], b_rob32, bar_w, label="Unroll ROB=32 (ROBFull)", color=colors[32])
    ax2.bar(list(x), b_rob64, bar_w, label="Unroll ROB=64 (ROBFull)", color=colors[64])
    ax2.bar([i + bar_w for i in x], b_rob192, bar_w, label="Unroll ROB=192 (ROBFull = 0)", color=colors[192])

    ax2.set_title("E2: Bloqueos Microarquitectónicos en N=128 (scalar_unroll)")
    ax2.set_xlabel("Ancho Superescalar (W)")
    ax2.set_ylabel("Eventos de ROB Lleno (Millones)")
    ax2.set_xticks(list(x))
    ax2.set_xticklabels([f"W = {w}" for w in widths])
    ax2.grid(axis="y", linestyle="--", alpha=0.5)
    ax2.legend(loc="upper left")

    for idx, w in enumerate(widths):
        lsq_ev = data[("scalar_unroll", 128, w, 192)]["lsq_full"]
        iq_ev = data[("scalar_unroll", 128, w, 192)]["iq_full"]
        if lsq_ev > 0 or iq_ev > 0:
            ax2.annotate(
                f"IQFull: {iq_ev}\nLSQFull: {lsq_ev}",
                xy=(idx + bar_w, 0.05), xytext=(0, 8),
                textcoords="offset points", ha="center",
                fontsize=7.5, color="#1f7a4d", fontweight="bold"
            )

    plt.tight_layout()
    plt.savefig(out_path, dpi=200)
    print(f"Grafico del Experimento 2 generado exitosamente en: {out_path}")


if __name__ == "__main__":
    main()