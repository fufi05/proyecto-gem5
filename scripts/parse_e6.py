#!/usr/bin/env python3
"""Resume el costo y rendimiento de las propuestas ejecutadas en E6."""

import csv
import math
from pathlib import Path

from parse_stats import extract_roi_stats


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results/e6"
OUTPUT = ROOT / "results/e6.csv"
EXPECTED_CHECKSUM = "checksum=-4.875000e+01"
FIELDS = (
    "proposal",
    "implementation",
    "cores",
    "issue_width",
    "vl_bits",
    "cost_units",
    "sim_seconds",
    "sim_ticks",
    "gemm_per_second",
    "performance_per_cost",
    "checksum",
)


def parse_meta(path):
    values = {}
    for item in path.read_text(encoding="utf-8").split():
        key, separator, value = item.partition("=")
        if not separator or key in values:
            raise ValueError(f"Metadatos inválidos en {path}: {item!r}")
        values[key] = value
    return values


def parse_run(run_dir):
    meta = parse_meta(run_dir / "meta.txt")
    required = {"proposal", "implementation", "cores", "width", "vl_units", "vl_bits"}
    if set(meta) != required:
        raise ValueError(f"Campos de metadatos inválidos en {run_dir}: {sorted(meta)}")

    log = (run_dir / "run.log").read_text(encoding="utf-8", errors="replace")
    if log.splitlines().count(EXPECTED_CHECKSUM) != 1:
        raise ValueError(f"Checksum ausente o incorrecto en {run_dir / 'run.log'}")

    stats = extract_roi_stats(run_dir / "stats.txt")
    try:
        cores = int(meta["cores"])
        width = int(meta["width"])
        vl_units = int(meta["vl_units"])
        vl_bits = int(meta["vl_bits"])
        seconds = float(stats["simSeconds"])
        ticks = int(float(stats["simTicks"]))
    except (KeyError, ValueError) as exc:
        raise ValueError(f"Faltan métricas válidas en {run_dir}") from exc

    if cores < 1 or width not in {1, 2, 4, 8} or vl_bits != vl_units * 128:
        raise ValueError(f"Configuración E6 inválida en {run_dir}")
    if meta["implementation"] not in {"sve", "pthreads", "pthreads_unroll"}:
        raise ValueError(f"Implementación E6 inválida en {run_dir}")
    cost = cores * (width / 2 + vl_units)
    if cost > 32 or seconds <= 0 or not math.isfinite(seconds) or ticks <= 0:
        raise ValueError(f"Costo o estadísticas fuera de rango en {run_dir}")

    return {
        "proposal": meta["proposal"],
        "implementation": meta["implementation"],
        "cores": cores,
        "issue_width": width,
        "vl_bits": vl_bits,
        "cost_units": f"{cost:g}",
        "sim_seconds": f"{seconds:.9g}",
        "sim_ticks": ticks,
        "gemm_per_second": f"{1 / seconds:.9g}",
        "performance_per_cost": f"{1 / (seconds * cost):.9g}",
        "checksum": EXPECTED_CHECKSUM.removeprefix("checksum="),
    }


def main():
    if not RESULTS.is_dir():
        raise SystemExit(f"No existe el directorio de resultados: {RESULTS}")

    run_dirs = sorted(path for path in RESULTS.iterdir() if path.is_dir() and (path / "meta.txt").is_file())
    if len(run_dirs) < 6:
        raise SystemExit(f"E6 requiere al menos 6 propuestas completas; hay {len(run_dirs)}")

    rows = [parse_run(path) for path in run_dirs]
    with OUTPUT.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(sorted(rows, key=lambda row: (float(row["cost_units"]), row["proposal"])))
    print(f"CSV E6 generado: {OUTPUT.relative_to(ROOT)} ({len(rows)} propuestas)")


if __name__ == "__main__":
    main()
