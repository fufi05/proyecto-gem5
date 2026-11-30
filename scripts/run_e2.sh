#!/usr/bin/env bash
# E2 reutiliza el barrido comun de E3; no inicia simulaciones independientes.
set -euo pipefail
cd "$(dirname "$0")/.."

python3 scripts/extract_e2.py
python3 scripts/plot_e2.py
echo "E2 completado: results/e2.csv y report/figures/e2_superscalar.png"