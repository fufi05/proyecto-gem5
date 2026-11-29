# Makefile - Proyecto gem5 GEMM (ARMv8 + SVE)
GEM5_DIR ?= $(HOME)/gem5

CC_NATIVE := gcc
CC_ARM    := aarch64-linux-gnu-gcc

CFLAGS_COMMON := -O2 -Wall -Wextra
CFLAGS_SCALAR := $(CFLAGS_COMMON) -fno-tree-vectorize -fno-tree-slp-vectorize
CFLAGS_ARM    := -static -mbranch-protection=none -DGEM5 -I$(GEM5_DIR)/include
LDFLAGS_ARM   := $(GEM5_DIR)/util/m5/build/arm64/out/libm5.a -lm

.PHONY: all native clean

all: src/gemm_scalar

# Binario AArch64 estatico enlazado con libm5.a para gem5
src/gemm_scalar: src/gemm_scalar.c
	$(CC_ARM) $(CFLAGS_SCALAR) $(CFLAGS_ARM) $< -o $@ $(LDFLAGS_ARM)

# Binario nativo x86_64 para validacion rapida (Paso 4a)
native: src/gemm_scalar_native

src/gemm_scalar_native: src/gemm_scalar.c
	$(CC_NATIVE) $(CFLAGS_SCALAR) $< -o $@ -lm

clean:
	rm -f src/gemm_scalar src/gemm_scalar_native