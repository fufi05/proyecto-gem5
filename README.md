# Proyecto gem5: Multiplicación de Matrices (GEMM)

Repositorio para la evaluación de arquitecturas paralelas para inferencia en el borde usando gem5 (ARMv8 + SVE).

## Esqueleto del repositorio
├─ src/        # gemm_scalar.c, gemm_sve.c, gemm_omp.c, false_sharing.c
├─ configs/    # scripts de configuración de gem5
├─ scripts/    # run_e1.sh … run_e6.sh, parse_stats.py
├─ results/    # m5out por corrida + CSV
└─ report/

## Entorno de Simulación Verificado (Paso 3)
- **Versión de gem5 (Commit Hash):** `9d368896ce119c17e1289dcbb18f33624724b843`
- **Compilador cruzado:** `aarch64-linux-gnu-gcc` (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
- **Binario compilado:** `build/ARM_MESI/gem5.opt` (Kconfig: `ARM` + `RUBY_PROTOCOL_MESI_Two_Level=y`)
- **Modelos de CPU verificados (`--list-cpu-types`):** `TimingSimpleCPU`, `MinorCPU`, `O3CPU` (alias de `ArmTimingSimpleCPU`, `ArmMinorCPU`, `ArmO3CPU`).


## Reproducibilidad

### Experimento 2: Arquitectura Superescalar (Ancho y ROB)
Para compilar el benchmark escalar, ejecutar el barrido de 12 configuraciones (`W = 1, 2, 4, 8` y `ROB = 32, 64, 192` con `N = 128`), extraer el CSV de la ROI y generar el gráfico:
```bash
./scripts/run_e2.sh
```
- **Salidas generadas:** `results/e2.csv` y `report/figures/e2_superscalar.png`.
- **Análisis en LaTeX:** `report/sections/e2.tex`.
## Reproducción de E4 (Multiprocesador)

- **Entorno:** WSL 2 (Ubuntu), gem5 v26.0.0.0 compilado para ARM (`build/ARM/gem5.opt`), modo SE, compilador cruzado `aarch64-linux-gnu-gcc` / `g++`.
- **Compilación de benchmarks (incluye `gemm_pthreads` estático):** `export GEM5_ROOT=$HOME/gem5 && bash scripts/build.sh`
- **Ejecución completa (1, 2, 4 y 8 núcleos, `O3CPU` ancho 2, N=64 y N=128):** `bash scripts/run_e4.sh` (regenera `results/e4.csv` y `results/e4_escalamiento.png`).
