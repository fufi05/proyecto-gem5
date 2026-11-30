#!/bin/bash
# Compila los benchmarks AArch64 estaticos. Se puede ejecutar desde cualquier directorio.
set -e
cd "$(dirname "$0")/.."

GEM5_ROOT=${GEM5_ROOT:-$HOME/Documentos/Arqui/Practica_cache_gem5/gem5}
GEM5_ROOT="$(realpath "$GEM5_ROOT")"
CC=aarch64-linux-gnu-gcc

case "${1:-}" in
  ""|gemm_pthreads|gemm_pthreads_unroll|false_sharing) ;;
  *) echo "Uso: $0 [gemm_pthreads|gemm_pthreads_unroll|false_sharing]" >&2; exit 2 ;;
esac

LIBM5="$GEM5_ROOT/util/m5/build/arm64/out/libm5.a"
[ -f "$LIBM5" ] || \
  (cd "$GEM5_ROOT/util/m5" && scons arm64.CROSS_COMPILE=aarch64-linux-gnu- build/arm64/out/m5)
[ -f "$LIBM5" ] || { echo "No existe $LIBM5" >&2; exit 1; }
INC="-I$GEM5_ROOT/include"

mkdir -p bin
if [ "${1:-}" != false_sharing ]; then
  $CC -O2 -static -fno-tree-vectorize -march=armv8-a -pthread -DGEM5 "$INC" src/gemm_pthreads.c "$LIBM5" -o bin/gemm_pthreads
fi
if [ "${1:-}" = "" ] || [ "${1:-}" = gemm_pthreads_unroll ]; then
  $CC -O2 -static -funroll-loops -march=armv8-a -pthread -DGEM5 "$INC" src/gemm_pthreads.c "$LIBM5" -o bin/gemm_pthreads_unroll
fi
if [ "${1:-}" != gemm_pthreads ]; then
  $CC -std=c11 -O2 -static -march=armv8-a -pthread -DGEM5_ROI "$INC" src/false_sharing.c "$LIBM5" -o bin/false_sharing
fi
[ -z "${1:-}" ] || exit 0

mkdir -p bin/qemu
# Escalar (sin +sve, sin autovectorizar)
$CC -O2 -static -fno-tree-vectorize -march=armv8-a src/gemm_scalar.c -o bin/qemu/gemm_scalar
$CC -O2 -static -fno-tree-vectorize -march=armv8-a -DGEM5 "$INC" src/gemm_scalar.c $LIBM5 -o bin/gemm_scalar
# Escalar desenrollado
$CC -O2 -static -fno-tree-vectorize -funroll-loops -march=armv8-a src/gemm_scalar.c -o bin/qemu/gemm_scalar_unroll
$CC -O2 -static -fno-tree-vectorize -funroll-loops -march=armv8-a -DGEM5 "$INC" src/gemm_scalar.c $LIBM5 -o bin/gemm_scalar_unroll
# SVE
$CC -O2 -static -march=armv8-a+sve src/gemm_sve.c -o bin/qemu/gemm_sve
$CC -O2 -static -march=armv8-a+sve -DGEM5 "$INC" src/gemm_sve.c $LIBM5 -o bin/gemm_sve
# Auxiliares
$CC -O2 -static src/hello.c -o bin/hello
$CC -O2 -static -march=armv8-a+sve src/sve_probe.c -o bin/sve_probe
echo "Build OK:"; ls -l bin
