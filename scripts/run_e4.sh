#!/bin/bash
set -e
cd "$(dirname "$0")/.."

GEM5="${GEM5_ROOT:-$HOME/gem5}/build/ARM/gem5.opt"

for N in 64 128; do
  for cores in 1 2 4 8; do
    out="results/e4/N${N}_n${cores}"
    [ -f "$out/meta.txt" ] && echo "Ya existe: $out" && continue
    mkdir -p "$out"
    echo "Corriendo E4: N=$N, cores=$cores (O3, width=2)..."
    "$GEM5" -d "$out" configs/arm_se.py \
      -n "$cores" --cpu o3 --width 2 --rob 192 --vl 1 \
      --bin bin/gemm_pthreads --args "$N" "$cores" > "$out/run.log" 2>&1
    if ! grep -q '^checksum=' "$out/run.log"; then
      echo "FALLO en $out (revisar $out/run.log)" >&2
      exit 1
    fi
    echo "impl=pthreads N=$N cores=$cores width=2 rob=192 cpu=o3" > "$out/meta.txt"
  done
done
python3 scripts/parse_e4.py
python3 scripts/plot_e4.py
echo "E4 completado."
