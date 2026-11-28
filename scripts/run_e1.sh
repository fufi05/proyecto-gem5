#!/usr/bin/env bash
# Automatizacion del Experimento 1 (Linea base: TimingSimple, Minor, O3 para N=64 y 128)
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
GEM5_DIR="${GEM5_DIR:-$HOME/gem5}"
DOCKER_IMG="ghcr.io/gem5/ubuntu-24.04_all-dependencies:latest"

# 1. Asegurar que el binario escalar AArch64 este compilado
make -C "$PROJECT_DIR" src/gemm_scalar

mkdir -p "$PROJECT_DIR/results/e1"

CPUS=("TimingSimpleCPU" "MinorCPU" "O3CPU")
SIZES=(64 128)

echo "=== Iniciando barrido E1 (6 configuraciones) ==="

# Lanzamos un unico contenedor que ejecuta las 6 corridas en lotes seguros
docker run --rm \
  -v "$GEM5_DIR":/gem5 \
  -v "$PROJECT_DIR":/proyecto \
  -w /gem5 -u "$(id -u):$(id -g)" \
  "$DOCKER_IMG" \
  bash -c '
    set -e
    for cpu in TimingSimpleCPU MinorCPU O3CPU; do
      for n in 64 128; do
        out_dir="/proyecto/results/e1/${cpu}_N${n}"
        mkdir -p "$out_dir"
        echo "[E1] Ejecutando CPU=$cpu con N=$n ..."
        ./build/ARM_MESI/gem5.opt -d "$out_dir" \
          configs/deprecated/example/se.py \
          --cpu-type="$cpu" --caches --l2cache \
          -c /proyecto/src/gemm_scalar -o "$n 0" > "$out_dir/sim.log" 2>&1 &
      done
      # Esperar por cada par de tamanos (maximo 2 procesos en paralelo para cuidar la RAM)
      wait
    done
  '

# 2. Extraer metricas de la ROI hacia results/e1.csv
python3 "$PROJECT_DIR/scripts/parse_stats.py" "$PROJECT_DIR/results/e1" > "$PROJECT_DIR/results/e1.csv"

echo "=== Experimento 1 completado. Resultados guardados en results/e1.csv ==="
cat "$PROJECT_DIR/results/e1.csv"