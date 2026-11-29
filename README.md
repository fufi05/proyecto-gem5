# proyecto-gem5
## Esqueleto del repositorio
├─ src/        # gemm_scalar.c, gemm_sve.c, gemm_omp.c, false_sharing.c
├─ configs/    # scripts de configuración de gem5
├─ scripts/    # run_e1.sh … run_e6.sh, parse_stats.py
├─ results/    # m5out por corrida + CSV
└─ report/

## Reproducción de E4 (Multiprocesador)

- **Entorno:** WSL 2 (Ubuntu), gem5 v26.0.0.0 compilado para ARM (`build/ARM/gem5.opt`), modo SE, compilador cruzado `aarch64-linux-gnu-gcc` / `g++`.
- **Compilación de benchmarks (incluye `gemm_pthreads` estático):**
  `export GEM5_ROOT=$HOME/gem5 && bash scripts/build.sh`
- **Ejecución completa y regeneración de CSV y gráfico (1, 2, 4 y 8 núcleos, `O3CPU` ancho 2, N=64 y N=128):**
  `bash scripts/run_e4.sh`
  Regenera `results/e4.csv` (`scripts/parse_e4.py`) y `results/e4_escalamiento.png` (`scripts/plot_e4.py`).
