#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

GEM5_ROOT=${GEM5_ROOT:-$HOME/Documentos/Arqui/Practica_cache_gem5/gem5}
GEM5=${GEM5:-$GEM5_ROOT/build/ARM/gem5.opt}
LIBM5="$GEM5_ROOT/util/m5/build/arm64/out/libm5.a"
SVE_BIN="results/e6/bin/gemm_sve"

if [[ ! -x "$GEM5" ]]; then
  echo "No se encontró gem5 ARM ejecutable: $GEM5" >&2
  exit 1
fi

GEM5_ROOT="$GEM5_ROOT" bash scripts/build.sh gemm_pthreads
GEM5_ROOT="$GEM5_ROOT" bash scripts/build.sh gemm_pthreads_unroll
if [[ ! -f "$LIBM5" ]]; then
  echo "No se encontró libm5 para ARM64: $LIBM5" >&2
  exit 1
fi
mkdir -p "$(dirname "$SVE_BIN")"
aarch64-linux-gnu-gcc -O2 -static -march=armv8-a+sve -DGEM5 \
  -I"$GEM5_ROOT/include" src/gemm_sve.c "$LIBM5" -o "$SVE_BIN"

run_proposal() {
  local proposal=$1 implementation=$2 cores=$3 width=$4 vl_units=$5
  local binary args out vl_bits
  vl_bits=$((vl_units * 128))
  out="results/e6/$proposal"
  if [[ -f "$out/meta.txt" ]]; then
    echo "Ya completada: $proposal"
    return
  fi
  if [[ -e "$out" ]]; then
    echo "La salida existe pero no está marcada como completa: $out" >&2
    exit 1
  fi

  case "$implementation" in
    sve)
      binary="$SVE_BIN"
      args=(128)
      ;;
    pthreads)
      binary="bin/gemm_pthreads"
      args=(128 "$cores")
      ;;
    pthreads_unroll)
      binary="bin/gemm_pthreads_unroll"
      args=(128 "$cores")
      ;;
    *)
      echo "Implementación desconocida: $implementation" >&2
      exit 1
      ;;
  esac

  mkdir -p "$out"
  "$GEM5" -d "$out" configs/arm_se.py --bin "$binary" \
    --args "${args[@]}" --cpu o3 --width "$width" --rob 192 \
    --vl "$vl_units" -n "$cores" > "$out/run.log" 2>&1
  if ! grep -qx 'checksum=-4.875000e+01' "$out/run.log"; then
    echo "Checksum ausente o incorrecto en $out/run.log" >&2
    exit 1
  fi
  if ! grep -q 'Begin Simulation Statistics' "$out/stats.txt" ||
     ! grep -q 'End Simulation Statistics' "$out/stats.txt"; then
    echo "Bloque de estadísticas incompleto en $out/stats.txt" >&2
    exit 1
  fi
  printf 'proposal=%s implementation=%s cores=%s width=%s vl_units=%s vl_bits=%s\n' \
    "$proposal" "$implementation" "$cores" "$width" "$vl_units" "$vl_bits" \
    > "$out/meta.txt"
  echo "Terminada: $proposal"
}

run_proposal sve_c1_w2_vl128 sve 1 2 1
run_proposal sve_c1_w4_vl256 sve 1 4 2
run_proposal sve_c1_w8_vl512 sve 1 8 4
run_proposal pthreads_c2_w2_vl128 pthreads 2 2 1
run_proposal pthreads_c4_w2_vl128 pthreads 4 2 1
run_proposal pthreads_c8_w2_vl128 pthreads 8 2 1
run_proposal pthreads_c8_w4_vl128 pthreads 8 4 1
run_proposal pthreads_unroll_c2_w2_vl128 pthreads_unroll 2 2 1
run_proposal pthreads_unroll_c4_w2_vl128 pthreads_unroll 4 2 1
run_proposal pthreads_unroll_c8_w2_vl128 pthreads_unroll 8 2 1
run_proposal pthreads_unroll_c8_w4_vl128 pthreads_unroll 8 4 1

python3 scripts/parse_e6.py
python3 scripts/make_figures_e6.py --e6 results/e6.csv --out report/figures
