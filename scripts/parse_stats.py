# /usr/bin/env python3
# Extractor de metricas de la Region de Interes (ROI) desde stats.txt de gem5.

import csv
import os
import re
import sys
from pathlib import Path

BEGIN_MARKER = "---------- Begin Simulation Statistics ----------"
END_MARKER = "---------- End Simulation Statistics   ----------"


def extract_roi_stats(stats_path):
    """Lee unicamente el primer bloque de estadisticas (la ROI) de stats.txt."""
    roi_data = {}
    in_roi = False

    with open(stats_path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            stripped = line.strip()
            if stripped.startswith("---------- Begin Simulation Statistics"):
                in_roi = True
                continue
            if stripped.startswith("---------- End Simulation Statistics"):
                if in_roi:
                    break
            if not in_roi or not stripped or stripped.startswith("#"):
                continue

            # Formato de gem5: nombre_metrica   valor   # comentario
            code_part = stripped.split("#", 1)[0].strip()
            parts = code_part.split()
            if len(parts) >= 2:
                key, val = parts[0], parts[1]
                roi_data[key] = val

    return roi_data


def get_first_available(stats, keys, default=""):
    """Devuelve el valor de la primera llave existente en el diccionario."""
    for k in keys:
        if k in stats:
            return stats[k]
    return default


def safe_float(val):
    try:
        return float(val)
    except (ValueError, TypeError):
        return None


def parse_run_directory(run_dir):
    """Extrae las metricas clave de una corrida individual."""
    stats_file = Path(run_dir) / "stats.txt"
    if not stats_file.is_file():
        return None

    stats = extract_roi_stats(stats_file)
    if not stats:
        return None

    sim_seconds = get_first_available(stats, ["simSeconds"])
    sim_ticks = get_first_available(stats, ["simTicks"])
    sim_insts = get_first_available(stats, [
        "simInsts",
        "board.processor.cores.core.committedInsts",
        "system.cpu.committedInsts",
        "system.cpu.commitStats0.numInsts",
    ])
    cycles = get_first_available(stats, [
        "board.processor.cores.core.numCycles",
        "system.cpu.numCycles",
        "system.cpu0.numCycles",
    ])

    ipc = get_first_available(stats, [
        "board.processor.cores.core.ipc",
        "system.cpu.ipc",
        "system.cpu0.ipc",
    ])
    cpi = get_first_available(stats, [
        "board.processor.cores.core.cpi",
        "system.cpu.cpi",
        "system.cpu0.cpi",
    ])

    insts_f = safe_float(sim_insts)
    cycles_f = safe_float(cycles)
    if (not ipc or ipc == "nan") and insts_f and cycles_f and cycles_f > 0:
        ipc = f"{insts_f / cycles_f:.6f}"
    if (not cpi or cpi == "nan") and insts_f and cycles_f and insts_f > 0:
        cpi = f"{cycles_f / insts_f:.6f}"

    l1d_misses = get_first_available(stats, [
        "board.cache_hierarchy.l1d-cache-0.overallMisses::total",
        "system.cpu.dcache.overallMisses::total",
        "system.cpu.dcache.overall_misses::total",
    ], default="0")
    l1d_miss_rate = get_first_available(stats, [
        "board.cache_hierarchy.l1d-cache-0.overallMissRate::total",
        "system.cpu.dcache.overallMissRate::total",
        "system.cpu.dcache.overall_miss_rate::total",
    ], default="0.000000")
    l2_misses = get_first_available(stats, [
        "board.cache_hierarchy.l2-cache-0.overallMisses::total",
        "system.l2.overallMisses::total",
        "system.l2.overall_misses::total",
    ], default="0")
    l2_miss_rate = get_first_available(stats, [
        "board.cache_hierarchy.l2-cache-0.overallMissRate::total",
        "system.l2.overallMissRate::total",
        "system.l2.overall_miss_rate::total",
    ], default="0.000000")

    rob_full = get_first_available(stats, [
        "board.processor.cores.core.rename.ROBFullEvents",
        "system.cpu.rename.ROBFullEvents",
        "system.cpu.rename.robFullEvents",
    ], default="0")
    iq_full = get_first_available(stats, [
        "board.processor.cores.core.rename.IQFullEvents",
        "board.processor.cores.core.iew.iewIQFullEvents",
        "system.cpu.rename.IQFullEvents",
        "system.cpu.iew.iewIQFullEvents",
    ], default="0")
    lsq_full = get_first_available(stats, [
        "board.processor.cores.core.rename.LSQFullEvents",
        "board.processor.cores.core.iew.lsqFullEvents",
        "system.cpu.rename.LSQFullEvents",
        "system.cpu.iew.lsqFullEvents",
    ], default="0")
    full_regs = get_first_available(stats, [
        "board.processor.cores.core.rename.fullRegistersEvents",
        "system.cpu.rename.fullRegistersEvents",
        "system.cpu.rename.FullRegisterEvents",
    ], default="0")
    branch_mispred = get_first_available(stats, [
        "board.processor.cores.core.commit.branchMispredicts",
        "board.processor.cores.core.branchPred.mispredicted_0::total",
        "system.cpu.commit.branchMispredicts",
        "system.cpu.iew.branchMispredicts",
        "system.cpu.branchPred.condIncorrect",
    ], default="0")

    run_name = Path(run_dir).name
    impl_val, n_val, width_val, rob_val = "scalar", "128", "", ""
    m_e3 = re.match(r"^(scalar(?:_unroll)?)_w(\d+)_rob(\d+)_N(\d+)$", run_name)
    if m_e3:
        impl_val, width_val, rob_val, n_val = m_e3.groups()
    elif run_name.startswith("w") and "_rob" in run_name:
        parts = run_name[1:].split("_rob", 1)
        width_val, rob_val = parts[0], parts[1]

    return {
        "run": run_name,
        "impl": impl_val,
        "N": n_val,
        "issue_width": width_val,
        "rob_entries": rob_val,
        "sim_seconds": sim_seconds,
        "sim_ticks": sim_ticks,
        "sim_insts": sim_insts,
        "num_cycles": cycles,
        "ipc": ipc,
        "cpi": cpi,
        "l1d_misses": l1d_misses,
        "l1d_miss_rate": l1d_miss_rate,
        "l2_misses": l2_misses,
        "l2_miss_rate": l2_miss_rate,
        "rob_full_events": rob_full,
        "iq_full_events": iq_full,
        "lsq_full_events": lsq_full,
        "full_reg_events": full_regs,
        "branch_mispredicts": branch_mispred,
    }


def main():
    if len(sys.argv) < 2:
        print(f"Uso: {sys.argv[0]} <directorio_resultados>", file=sys.stderr)
        sys.exit(1)

    base_dir = Path(sys.argv[1])
    if not base_dir.is_dir():
        print(f"Error: {base_dir} no es un directorio valido.", file=sys.stderr)
        sys.exit(1)

    rows = []
    for sub in sorted(base_dir.iterdir()):
        if sub.is_dir():
            row = parse_run_directory(sub)
            if row:
                rows.append(row)

    fieldnames = [
        "run", "impl", "N", "issue_width", "rob_entries", "sim_seconds", "sim_ticks", "sim_insts", "num_cycles",
        "ipc", "cpi", "l1d_misses", "l1d_miss_rate", "l2_misses",
        "l2_miss_rate", "rob_full_events", "iq_full_events",
        "lsq_full_events", "full_reg_events", "branch_mispredicts"
    ]

    writer = csv.DictWriter(sys.stdout, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)


if __name__ == "__main__":
    main()