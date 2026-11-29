#!/usr/bin/env bash
# Automatizacion del Experimento 2 (Superescalar: Ancho 1, 2, 4, 8 x ROB 32, 64, 192 con N=128)
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
GEM5_DIR="${GEM5_DIR:-$HOME/gem5}"
DOCKER_IMG="ghcr.io/gem5/ubuntu-24.04_all-dependencies:latest"

# 1. Asegurar que el binario escalar AArch64 este compilado
make -C "$PROJECT_DIR" src/gemm_scalar

mkdir -p "$PROJECT_DIR/results/e2"

echo "=== Iniciando barrido E2: Arquitectura Superescalar (12 configuraciones, N=128) ==="

docker run --rm \
  -v "$GEM5_DIR":/gem5 \
  -v "$PROJECT_DIR":/proyecto \
  -w /gem5 -u "$(id -u):$(id -g)" \
  "$DOCKER_IMG" \
  bash -c '
    set -e
    running=0
    for w in 1 2 4 8; do
      for rob in 32 64 192; do
        tag="w$(printf "%02d" $w)_rob$(printf "%03d" $rob)"
        out_dir="/proyecto/results/e2/${tag}"
        mkdir -p "$out_dir"
        echo "[E2] Lanzando $tag (Ancho=$w, ROB=$rob) ..."

        ./build/ARM_MESI/gem5.opt -d "$out_dir" \
          configs/deprecated/example/se.py \
          --cpu-type=O3CPU --caches --l2cache \
          --param "system.cpu[0].fetchWidth=$w" \
          --param "system.cpu[0].decodeWidth=$w" \
          --param "system.cpu[0].renameWidth=$w" \
          --param "system.cpu[0].dispatchWidth=$w" \
          --param "system.cpu[0].issueWidth=$w" \
          --param "system.cpu[0].wbWidth=$w" \
          --param "system.cpu[0].commitWidth=$w" \
          --param "system.cpu[0].numROBEntries=$rob" \
          -c /proyecto/src/gemm_scalar -o "128 0" > "$out_dir/sim.log" 2>&1 &

        running=$((running + 1))
        # Ejecutar en lotes de 3 procesos simultaneos para mantener bajo el uso de RAM
        if [ "$running" -ge 3 ]; then
          wait
          running=0
        fi
      done
    done
    wait
  '

# 2. Extraer metricas de la ROI hacia results/e2.csv
python3 "$PROJECT_DIR/scripts/parse_stats.py" "$PROJECT_DIR/results/e2" > "$PROJECT_DIR/results/e2.csv"

echo "=== Experimento 2 completado. Resultados guardados en results/e2.csv ==="
cat "$PROJECT_DIR/results/e2.csv"