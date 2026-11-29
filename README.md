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

### Experimento 5: Coherencia y falso compartido

Para reproducir el CSV y la figura de las 12 corridas de falso compartido ya publicadas, ejecuta `python3 scripts/reproducir_e5.py` desde la raíz del repositorio. El script requiere Matplotlib y escribe en `results/e5/resumen/`.

Para completar el barrido de GEMM paralelo, usa el mismo kernel de E4 con las configuraciones Ruby de E5. Los tamaños son 64 y 128, con 2, 4 y 8 núcleos para cada protocolo. Se requieren el compilador cruzado de AArch64 y los ejecutables ARM de gem5 compatibles con ambos protocolos. Apunta `GEM5_ROOT` a tu instalación.

```bash
export GEM5_ROOT=/ruta/a/gem5
bash scripts/build.sh gemm_pthreads
python3 scripts/ejecutar_e5.py --benchmark gemm_paralelo --piloto --ejecutar
```

El piloto ejecuta una corrida por protocolo con `N=16` y 2 hilos. Guarda los archivos en `results/e5_piloto/` y comprueba el checksum `-3.4375`. Si la instalación usa un solo binario con ambos protocolos, añade `--gem5-all` al piloto y al barrido. Para compilaciones separadas con nombres distintos de los del CSV, usa `--mesi RUTA` y `--moesi RUTA`.

Cuando pase el piloto:

```bash
python3 scripts/ejecutar_e5.py --benchmark gemm_paralelo --ejecutar
python3 scripts/reproducir_e5.py --benchmark gemm_paralelo
```

El ejecutor comprueba el checksum de la matriz por tamaño (`26.1875` con `N=64` y `-48.75` con `N=128`). El resumen verifica las 12 corridas, toma el primer bloque de estadísticas, genera `results/e5/resumen/metricas_gemm_paralelo.csv` y escribe la tabla `gemm_coherencia.tex` en la misma carpeta. El informe carga esa tabla al compilar desde `report/`.

Si gem5 se detiene durante el barrido, conserva la carpeta fallida con otro nombre y repite esa corrida y las faltantes con `--corrida ID` por cada una. Los identificadores están en `scripts/corridas_E5.csv`. El ejecutor evita sobrescribir las corridas existentes. Para publicar la evidencia, añade las carpetas nuevas y los dos resúmenes. Las salidas de E5 están cubiertas por `.gitignore`, por lo que estas rutas requieren `git add -f` cuando estén verificadas.

### Experimento 6: propuestas bajo presupuesto

Para ejecutar y resumir siete propuestas con `N=128`:

```bash
export GEM5_ROOT=/ruta/a/gem5
bash scripts/run_e6.sh
```

El barrido incluye tres propuestas SVE de un núcleo y cuatro propuestas
paralelas con pthreads. Todas usan O3, ROB=192 y costo
`núcleos × (ancho/2 + VL/128) ≤ 32`; el resumen calcula rendimiento/costo
como `1 / (simSeconds × costo)`. Las corridas comprueban el checksum
`-48.75` y generan `results/e6.csv`. Las simulaciones multinúcleo usan cachés
L1 privadas y L2 compartida.

La selección del binario gem5 debe concordar con la configuración de caché:
este barrido usa la jerarquía clásica y no compara MESI/MOESI. La evidencia de
esos protocolos permanece en la rama E5; el gem5 ARM disponible para estas
corridas está compilado con CHI, no con MESI_Two_Level ni MOESI_CMP_directory.
