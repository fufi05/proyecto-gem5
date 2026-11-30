#!/usr/bin/env python3
"""make_figures_e6.py - figuras IEEE (escala de grises) para E6 a partir de e6.csv.
Uso: python3 make_figures_e6.py [--e6 e6.csv] [--out .]
Salida: fig5_e6_rendimiento, fig6_e6_rend_costo, fig7_e6_pareto (.pdf y .png)
"""
import argparse
import pathlib

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

W1, W2 = 3.5, 7.16
mpl.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Liberation Serif", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
    "axes.linewidth": 0.6, "lines.linewidth": 1.0, "lines.markersize": 4.5,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "pdf.fonttype": 42, "ps.fonttype": 42, "savefig.dpi": 600,
})

p = argparse.ArgumentParser()
p.add_argument("--e6", default="e6.csv")
p.add_argument("--out", default=".")
a = p.parse_args()
out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)

d = pd.read_csv(a.e6)
# orden: SVE (ancho creciente) y luego pthreads (nucleos, ancho)
d["ord"] = d.implementation.map({"sve": 0, "pthreads": 1, "pthreads_unroll": 2})
d = d.sort_values(["ord", "cores", "issue_width"]).reset_index(drop=True)


def label(r):
    if r.implementation == "sve":
        return f"SVE\nw{r.issue_width}, VL{r.vl_bits}"
    if r.implementation == "pthreads_unroll":
        return f"pthreads\nunroll {r.cores}c, w{r.issue_width}"
    return f"pthreads\n{r.cores}c, w{r.issue_width}"


def short(r):
    if r.implementation == "sve":
        return f"SVE w{r.issue_width}/VL{r.vl_bits}"
    if r.implementation == "pthreads_unroll":
        return f"pthreads unroll {r.cores}c w{r.issue_width}"
    return f"pthreads {r.cores}c w{r.issue_width}"


d["lab"] = d.apply(label, axis=1)
d["short"] = d.apply(short, axis=1)
style = {
    "sve": dict(color="0.25", hatch=""),
    "pthreads": dict(color="0.85", hatch="////"),
    "pthreads_unroll": dict(color="0.55", hatch="xxxx"),
}
names = {
    "sve": "SVE, 1 núcleo",
    "pthreads": "pthreads, kernel escalar",
    "pthreads_unroll": "pthreads, kernel desenrollado",
}


def grid(ax, axis="y"):
    ax.grid(True, axis=axis, lw=0.3, ls=":", color="0.6"); ax.set_axisbelow(True)


def save(fig, name):
    fig.savefig(out / f"{name}.pdf", bbox_inches="tight", pad_inches=0.02)
    fig.savefig(out / f"{name}.png", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig); print("OK", name)


def bars(col, ylabel, name, fmt, ylim, panel):
    fig, ax = plt.subplots(figsize=(W2, 2.4))
    x = np.arange(len(d))
    for impl in ("sve", "pthreads", "pthreads_unroll"):
        m = (d.implementation == impl).values
        b = ax.bar(x[m], d.loc[m, col], 0.62, label=names[impl], edgecolor="k",
                   linewidth=0.6, **style[impl])
        for xi, v in zip(x[m], d.loc[m, col]):
            ax.text(xi, v + ylim * 0.012, fmt(v), ha="center", va="bottom", fontsize=6.5)
    ax.set_xticks(x); ax.set_xticklabels(d.lab, fontsize=6.5)
    ax.set_ylabel(ylabel); ax.set_ylim(0, ylim)
    ax.text(0.015, 0.97, panel, transform=ax.transAxes, va="top", fontsize=8)
    ax.axvline(2.5, color="0.5", lw=0.5, ls="--")
    ax.legend(loc="upper right", frameon=False)
    grid(ax); fig.tight_layout()
    save(fig, name)


def pareto(df):
    keep = []
    for i, r in df.iterrows():
        dom = ((df.cost_units <= r.cost_units) & (df.gemm_per_second >= r.gemm_per_second) &
               ((df.cost_units < r.cost_units) | (df.gemm_per_second > r.gemm_per_second))).any()
        if not dom:
            keep.append(i)
    return df.loc[keep].sort_values("cost_units")


def fig7():
    fig, ax = plt.subplots(figsize=(W1, 2.9))
    ax.text(0.02, 0.97, "(c)", transform=ax.transAxes, va="top", fontsize=8)
    for impl, mk, fc in (
        ("sve", "o", "k"),
        ("pthreads", "s", "white"),
        ("pthreads_unroll", "^", "0.55"),
    ):
        m = d[d.implementation == impl]
        ax.scatter(m.cost_units, m.gemm_per_second, marker=mk, s=26, facecolor=fc,
                   edgecolor="k", linewidth=0.8, zorder=3, label=names[impl])
    f = pareto(d)
    ax.plot(f.cost_units, f.gemm_per_second, color="k", lw=0.8, ls="--",
            zorder=2, label="Frente de Pareto")
    off = {"SVE w2/VL128": (-4, 7), "SVE w4/VL256": (5, -9), "SVE w8/VL512": (5, -2),
           "pthreads 2c w2": (5, -3), "pthreads 4c w2": (5, -3),
           "pthreads 8c w2": (-24, 7), "pthreads 8c w4": (-34, 7)}
    for _, r in d.iterrows():
        dx, dy = off.get(r.short, (3, 3))
        ax.annotate(r.short, (r.cost_units, r.gemm_per_second), xytext=(dx, dy),
                    textcoords="offset points", fontsize=6)
    ax.set_xlabel("Costo (unidades)"); ax.set_ylabel("Rendimiento (GEMM/s)")
    ax.set_xlim(0, 27); ax.set_ylim(0, 4000)
    ax.legend(loc="upper right", frameon=False)
    grid(ax, "both"); fig.tight_layout()
    save(fig, "fig7_e6_pareto")


bars("gemm_per_second", "Rendimiento (GEMM/s)", "fig5_e6_rendimiento",
     lambda v: f"{v:.0f}", 4000, "(a)")
bars("performance_per_cost", "Rendimiento / costo (GEMM/s por unidad)", "fig6_e6_rend_costo",
     lambda v: f"{v:.0f}", 600, "(b)")
fig7()
