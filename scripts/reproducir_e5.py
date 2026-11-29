#!/usr/bin/env python3
"""Regenera los resúmenes del microbenchmark y del GEMM paralelo de E5."""

import argparse
from configparser import Error as ConfigError
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path

from ejecutar_e5 import BENCHMARKS, PROTOCOLS
from registrar_e5 import HERE, register, write_csv


CORES = (2, 4, 8)
VARIANTS = ("nopad", "pad")
GEMM_SIZES = (64, 128)
METRICS = (
    ("invalidaciones", "Invalidaciones explícitas de L1"),
    ("mensajes_coherencia", "Pasos de mensajes por conmutador"),
    ("latencia_media_fallo", "Latencia media de fallo (ciclos Ruby)"),
    ("traspasos_linea_modificada", "Traspasos de líneas modificadas"),
)
OUTPUTS = {
    "false_sharing": ("metricas_falso_compartido.csv", "falso_compartido.png"),
    "gemm_paralelo": ("metricas_gemm_paralelo.csv", "gemm_coherencia.tex"),
}


def load_runs(plan, workdir, benchmark):
    with plan.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        columns = list(reader.fieldnames or [])
        rows = [row for row in reader if row["benchmark"] == benchmark]

    group_field = "variante" if benchmark == "false_sharing" else "gemm_n"
    groups = VARIANTS if benchmark == "false_sharing" else tuple(map(str, GEMM_SIZES))
    expected = {(protocol, group, cores) for protocol in PROTOCOLS
                for group in groups for cores in CORES}
    planned = {(row["protocolo"], row[group_field], int(row["nucleos"])) for row in rows}
    if planned != expected or len(rows) != len(expected):
        raise ValueError(f"{benchmark}: se requieren las 12 combinaciones del barrido")

    for row in rows:
        stats = workdir / row["stats_txt"]
        values = register(row, stats, stats.parent, 1,
                          require_false_sharing_roi=benchmark == "false_sharing")
        if values["estado"] != "stats_y_evidencia_revisadas":
            raise ValueError(f"{row['corrida_id']}: {values['observaciones']}")
        row.update(values)
        columns.extend(field for field in values if field not in columns)
    return rows, columns


def plot(rows, target):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.patches import Patch

    by_case = {(row["protocolo"], row["variante"], int(row["nucleos"])): row for row in rows}
    series = (
        (PROTOCOLS[0], "nopad", "MESI · sin relleno", "#174A73"),
        (PROTOCOLS[0], "pad", "MESI · con relleno", "#75A8C9"),
        (PROTOCOLS[1], "nopad", "MOESI · sin relleno", "#A84B1B"),
        (PROTOCOLS[1], "pad", "MOESI · con relleno", "#F0AB73"),
    )
    fig, axes = plt.subplots(2, 2, figsize=(11, 7), sharex=True)
    fig.suptitle("E5 · Falso compartido con Ruby", fontsize=16)
    fig.legend(handles=[Patch(facecolor=color, label=label) for _, _, label, color in series],
               loc="upper center", bbox_to_anchor=(0.5, 0.93), ncol=4, frameon=False)
    positions = range(len(CORES))
    width = 0.18
    for ax, (metric, title) in zip(axes.flat, METRICS):
        for index, (protocol, variant, _, color) in enumerate(series):
            offset = (index - 1.5) * width
            heights = [float(by_case[protocol, variant, count][metric]) for count in CORES]
            ax.bar([x + offset for x in positions], heights, width, color=color)
        ax.set_title(title)
        ax.set_xticks(positions, labels=CORES)
        ax.ticklabel_format(axis="y", style="sci", scilimits=(0, 5), useMathText=True)
        ax.grid(axis="y", alpha=0.25)
        ax.set_axisbelow(True)
    for ax in axes[-1]:
        ax.set_xlabel("Núcleos")
    fig.tight_layout(rect=(0, 0, 1, 0.87))
    fig.savefig(target, dpi=180)
    plt.close(fig)


def write_gemm_table(rows, target):
    by_case = {(row["protocolo"], int(row["gemm_n"]), int(row["nucleos"])): row for row in rows}
    metrics = (
        ("invalidaciones", "Inv. L1", 0),
        ("mensajes_coherencia", "Pasos de mensajes", 0),
        ("latencia_media_fallo", "Lat. (ciclos)", 2),
        ("tiempo_simulado_ms", "Tiempo (ms)", 4),
    )
    lines = [
        r"\begin{table*}[!t]",
        r"\centering",
        r"\caption{GEMM paralelo en E5. Métricas del primer bloque de estadísticas (ROI).}",
        r"\label{tab:e5_gemm}",
        r"\begin{tabular}{rr*{8}{r}}",
        r"\hline",
        " & ".join(["", ""] + [
            rf"\multicolumn{{2}}{{c}}{{{label}}}" for _, label, _ in metrics
        ]) + r" \\",
        " & ".join(["$N$", "Núcleos"] + ["MESI", "MOESI"] * len(metrics)) + r" \\",
        r"\hline",
    ]
    for size in GEMM_SIZES:
        for cores in CORES:
            protocol_rows = [by_case[protocol, size, cores] for protocol in PROTOCOLS]
            fields = [str(size), str(cores)]
            for key, _, precision in metrics:
                fields.extend(format(Decimal(row[key]), f".{precision}f").replace(".", "{,}")
                              for row in protocol_rows)
            lines.append(" & ".join(fields) + r" \\")
    lines.extend((r"\hline", r"\end{tabular}", r"\end{table*}", ""))
    comparisons = [
        (Decimal(by_case[PROTOCOLS[0], size, cores]["tiempo_simulado_ms"]),
         Decimal(by_case[PROTOCOLS[1], size, cores]["tiempo_simulado_ms"]))
        for size in GEMM_SIZES for cores in CORES
    ]
    mesi_faster = sum(mesi < moesi for mesi, moesi in comparisons)
    moesi_faster = sum(moesi < mesi for mesi, moesi in comparisons)
    ties = len(comparisons) - mesi_faster - moesi_faster
    lines.append(
        f"De los {len(comparisons)} pares con igual tamaño y número de núcleos, "
        f"MESI registró un tiempo menor en {mesi_faster}, MOESI en {moesi_faster} "
        f"y hubo {ties} empates a la precisión del CSV."
    )
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=HERE / "corridas_E5.csv", help="CSV de corridas")
    parser.add_argument("--trabajo", type=Path, default=HERE.parent,
                        help="Raíz de las rutas de estadísticas del CSV")
    parser.add_argument("--salida", type=Path, help="Carpeta de salida (por defecto, results/e5/resumen)")
    parser.add_argument("--benchmark", choices=(*BENCHMARKS, "todos"),
                        default="false_sharing", help="Carga de trabajo que se va a resumir")
    args = parser.parse_args()
    destination = args.salida or args.trabajo / "results/e5/resumen"
    benchmarks = BENCHMARKS if args.benchmark == "todos" else (args.benchmark,)
    plan = args.csv.resolve()
    for benchmark in benchmarks:
        csv_name, _ = OUTPUTS[benchmark]
        if (destination / csv_name).resolve() == plan:
            parser.error("El CSV de salida debe ser distinto del CSV de corridas")

    try:
        summaries = {
            benchmark: load_runs(args.csv, args.trabajo, benchmark)
            for benchmark in benchmarks
        }
        destination.mkdir(parents=True, exist_ok=True)
        for benchmark, (rows, columns) in summaries.items():
            csv_name, artifact_name = OUTPUTS[benchmark]
            csv_output = destination / csv_name
            artifact = destination / artifact_name
            if benchmark == "gemm_paralelo":
                write_gemm_table(rows, artifact)
            else:
                plot(rows, artifact)
            write_csv(csv_output, columns, rows)
            print(f"{len(rows)} corridas verificadas\n{csv_output}\n{artifact}")
    except ImportError as exc:
        parser.exit(1, f"Error al importar Matplotlib: {exc}\n")
    except (OSError, ValueError, KeyError, InvalidOperation, ConfigError) as exc:
        parser.exit(1, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
