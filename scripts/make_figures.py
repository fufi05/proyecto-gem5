#!/usr/bin/env python3
"""make_figures.py - figuras en formato IEEE (blanco y negro / escala de grises)
a partir de e1.csv y e3.csv (salida de scripts/parse_stats.py).

Uso:  python3 make_figures.py [--e1 e1.csv] [--e3 e3.csv] [--out .]
Salida: fig1_e1_cpu, fig2_ipc_ancho_rob, fig3_speedup_sve, fig4_ciclos_fallos_l1
        (cada una en .pdf vectorial y .png a 600 dpi)
Anchos IEEE: 1 columna = 3.5 in, 2 columnas = 7.16 in.
"""
import argparse
import pathlib

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter, ScalarFormatter

W1, W2 = 3.5, 7.16

mpl.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Liberation Serif", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
    "axes.linewidth": 0.6, "lines.linewidth": 1.0, "lines.markersize": 4,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "pdf.fonttype": 42, "ps.fonttype": 42,      # fuentes embebidas (requisito IEEE)
    "savefig.dpi": 600,
})

p = argparse.ArgumentParser()
p.add_argument("--e1", default="e1.csv")
p.add_argument("--e3", default="e3.csv")
p.add_argument("--out", default=".")
a = p.parse_args()
out = pathlib.Path(a.out)
out.mkdir(parents=True, exist_ok=True)
e1 = pd.read_csv(a.e1)
e3 = pd.read_csv(a.e3)


def save(fig, name):
    fig.savefig(out / f"{name}.pdf", bbox_inches="tight", pad_inches=0.02)
    fig.savefig(out / f"{name}.png", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    print("OK", name)


def grid(ax):
    ax.grid(True, lw=0.3, ls=":", color="0.6")
    ax.set_axisbelow(True)


def plain_log2(ax, xt=None, yt=None):
    if xt is not None:
        ax.set_xscale("log", base=2); ax.set_xticks(xt)
        ax.xaxis.set_major_formatter(ScalarFormatter()); ax.minorticks_off()
    if yt is not None:
        ax.set_yscale("log", base=2); ax.set_yticks(yt)
        ax.yaxis.set_major_formatter(ScalarFormatter())
    ax.minorticks_off()


# ---------------------------------------------------------------- Fig. 1
def fig1():
    cpus = [("timing", "TimingSimple"), ("minor", "Minor"), ("o3", "O3")]
    impls = [("scalar", "Escalar original", "////", "0.85"),
             ("scalar_unroll", "Escalar desenrollado", "", "0.30")]
    fig, axs = plt.subplots(1, 2, figsize=(W2, 2.2), sharey=True)
    for ax, N, tag in zip(axs, (64, 128), ("(a)", "(b)")):
        x = np.arange(len(cpus)); w = 0.36
        for k, (impl, lab, hatch, col) in enumerate(impls):
            v = [float(e1[(e1.impl == impl) & (e1.N == N) & (e1.cpu == c)].cycles.iloc[0]) / N**3
                 for c, _ in cpus]
            bars = ax.bar(x + (k - 0.5) * w, v, w, label=lab, color=col,
                          edgecolor="k", linewidth=0.6, hatch=hatch)
            for b, val in zip(bars, v):
                ax.text(b.get_x() + b.get_width() / 2, val + 0.2, f"{val:.1f}",
                        ha="center", va="bottom", fontsize=6.5)
        ax.set_xticks(x); ax.set_xticklabels([l for _, l in cpus])
        ax.set_ylim(0, 13.5)
        ax.text(0.02, 0.95, f"{tag} N = {N}", transform=ax.transAxes, va="top", fontsize=8)
        grid(ax)
    axs[0].set_ylabel("Ciclos por MAC")
    axs[1].legend(loc="upper right", frameon=False)
    fig.tight_layout(w_pad=0.8)
    save(fig, "fig1_e1_cpu")


# ---------------------------------------------------------------- Fig. 2
def fig2():
    rows = [("scalar", "Escalar original"), ("scalar_unroll", "Escalar desenrollado")]
    fig, axs = plt.subplots(2, 2, figsize=(W2, 3.6), constrained_layout=True)
    im = None
    for i, (impl, lab) in enumerate(rows):
        for j, N in enumerate((64, 128)):
            ax = axs[i, j]
            d = (e3[(e3.impl == impl) & (e3.N == N)]
                 .pivot(index="width", columns="rob", values="ipc")
                 .sort_index(ascending=False))
            im = ax.imshow(d.values, cmap="Greys", vmin=0.6, vmax=3.2, aspect="auto")
            for r in range(d.shape[0]):
                for c in range(d.shape[1]):
                    v = d.values[r, c]
                    ax.text(c, r, f"{v:.2f}", ha="center", va="center", fontsize=7,
                            color="white" if v > 1.9 else "black")
            ax.set_xticks(range(d.shape[1])); ax.set_xticklabels(d.columns)
            ax.set_yticks(range(d.shape[0])); ax.set_yticklabels(d.index)
            ax.set_title(f"({'abcd'[2 * i + j]}) {lab}, N = {N}", fontsize=8)
            if i == 1: ax.set_xlabel("Entradas del ROB")
            if j == 0: ax.set_ylabel("Ancho del pipeline")
            for s in ax.spines.values(): s.set_linewidth(0.6)
    cb = fig.colorbar(im, ax=axs, shrink=0.9, pad=0.02)
    cb.set_label("IPC"); cb.ax.tick_params(labelsize=7); cb.outline.set_linewidth(0.6)
    save(fig, "fig2_ipc_ancho_rob")


# ---------------------------------------------------------------- Fig. 3
def fig3():
    def base(impl):
        return e3[(e3.impl == impl) & (e3.width == 8) & (e3.rob == 192)].set_index("N")
    bases = [("desenrollado", base("scalar_unroll")), ("original", base("scalar"))]
    sve = e3[e3.impl == "sve"]
    vls = np.array([128, 256, 512, 1024])
    fig, axs = plt.subplots(1, 2, figsize=(W2, 2.5), sharey=True)
    for ax, (bname, b), tag in zip(axs, bases, ("(a)", "(b)")):
        for N, mk, ls in ((64, "o", "-"), (128, "s", "--")):
            d = sve[sve.N == N].sort_values("vl")
            ax.plot(d.vl * 128, b.loc[N, "cycles"] / d.cycles, marker=mk, ls=ls,
                    color="k", mfc="k" if N == 64 else "white", label=f"SVE, N = {N}")
        ax.plot(vls, vls / 32, ls=":", color="0.35", label="Ideal por carriles (VL/32)")
        plain_log2(ax, xt=vls, yt=[2, 4, 8, 16, 32, 64]); ax.set_ylim(2, 64)
        ax.set_xlabel("Longitud de vector VL (bits)")
        ax.text(0.03, 0.95, f"{tag} Base: escalar {bname}", transform=ax.transAxes,
                va="top", fontsize=8)
        grid(ax)
    axs[0].set_ylabel("Speedup en ciclos")
    axs[1].legend(loc="lower right", frameon=False)
    fig.tight_layout(w_pad=0.8)
    save(fig, "fig3_speedup_sve")


# ---------------------------------------------------------------- Fig. 4
def fig4():
    sve = e3[e3.impl == "sve"].copy()
    sve["vl_bits"] = sve.vl * 128
    sve["cyc_iter"] = sve.cycles / (sve.N**3 / (sve.vl_bits / 32))
    sve["l1d_pct"] = sve.l1d_miss * 100
    vls = [128, 256, 512, 1024]
    fig, axs = plt.subplots(1, 2, figsize=(W2, 2.3))
    for ax, col, ylab, tag in ((axs[0], "cyc_iter", "Ciclos por iteración vectorial", "(a)"),
                               (axs[1], "l1d_pct", "Tasa de fallos de L1D (%)", "(b)")):
        for N, mk, ls in ((64, "o", "-"), (128, "s", "--")):
            d = sve[sve.N == N].sort_values("vl_bits")
            ax.plot(d.vl_bits, d[col], marker=mk, ls=ls, color="k",
                    mfc="k" if N == 64 else "white", label=f"N = {N}")
        ax.set_xscale("log", base=2); ax.set_xticks(vls)
        ax.xaxis.set_major_formatter(ScalarFormatter()); ax.minorticks_off()
        ax.set_xlabel("Longitud de vector VL (bits)"); ax.set_ylabel(ylab)
        ax.text(0.03, 0.95, tag, transform=ax.transAxes, va="top", fontsize=8)
        grid(ax)
    axs[0].set_ylim(0, 9)
    axs[1].set_yscale("log"); axs[1].set_yticks([0.1, 1, 10, 100])
    axs[1].yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    axs[1].minorticks_off()
    axs[1].set_ylim(0.05, 100)
    axs[0].legend(loc="upper left", bbox_to_anchor=(0.0, 0.90), frameon=False)
    fig.tight_layout(w_pad=1.0)
    save(fig, "fig4_ciclos_fallos_l1")


if __name__ == "__main__":
    fig1(); fig2(); fig3(); fig4()
