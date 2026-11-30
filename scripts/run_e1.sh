#!/bin/bash
# E1: linea base de un nucleo, GEMM escalar, TimingSimple / Minor / O3 (ancho 8, ROB 192)
cd "$(dirname "$0")/.."
source scripts/common.sh
mkdir -p results
for N in 64 128; do
  for cpu in timing minor o3; do
    for impl in scalar scalar_unroll; do
      run $impl $N 8 192 4 results/e1/${impl}_${cpu}_N$N $cpu
    done
  done
done
python3 scripts/parse_stats.py results/e1 > results/e1.csv
python3 scripts/make_figures.py --e1 results/e1.csv --e3 results/e3.csv --out report/figures
echo "Listo: results/e1.csv"