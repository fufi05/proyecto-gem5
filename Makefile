# Makefile wrapper: scripts/build.sh es el unico camino oficial de compilacion.
.PHONY: all build clean

all build:
	GEM5_ROOT="$${GEM5_ROOT:-$${HOME}/gem5}" bash scripts/build.sh

clean:
	rm -rf bin