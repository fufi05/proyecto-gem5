#!/usr/bin/env python3
"""Genera results/e2.csv a partir del barrido compartido de results/e3."""

import csv
from pathlib import Path

from parse_stats import parse_run_directory


ROOT = Path(__file__).resolve().parents[1]
E3 = ROOT / "results" / "e3"
OUTPUT = ROOT / "results" / "e2.csv"


def main():
    rows = []
    for run_dir in sorted(E3.iterdir()):
        if not run_dir.is_dir():
            continue
        row = parse_run_directory(run_dir)
        if not row:
            continue
        if row["impl"] not in {"scalar", "scalar_unroll"}:
            continue
        if row["N"] not in {"64", "128"}:
            continue
        if row["issue_width"] not in {"1", "2", "4", "8"}:
            continue
        if row["rob_entries"] not in {"32", "64", "192"}:
            continue
        rows.append(row)

    if len(rows) != 48:
        raise SystemExit(
            f"E2 requiere 48 corridas comunes (2 kernels x 2 N x 4 W x 3 ROB); hay {len(rows)}"
        )

    fieldnames = [
        "run", "impl", "N", "issue_width", "rob_entries", "sim_seconds",
        "sim_ticks", "sim_insts", "num_cycles", "ipc", "cpi", "l1d_misses",
        "l1d_miss_rate", "l2_misses", "l2_miss_rate", "rob_full_events",
        "iq_full_events", "lsq_full_events", "full_reg_events",
        "branch_mispredicts",
    ]
    with OUTPUT.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"CSV E2 generado: {OUTPUT.relative_to(ROOT)} ({len(rows)} filas)")


if __name__ == "__main__":
    main()
