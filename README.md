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

El [barrido publicado](results/e5/) contiene 24 corridas con Ruby. El microbenchmark de falso compartido compara `pad` y `nopad` con 2, 4 y 8 núcleos. GEMM paralelo usa matrices de `N=64` y `N=128` con los mismos números de núcleos. Ambos barridos usan `MESI_Two_Level` y `MOESI_CMP_directory`.

#### Regenerar los resultados publicados

Desde la raíz del repositorio, ejecuta estos comandos con Python 3. La gráfica de falso compartido requiere Matplotlib. Para este paso basta con la evidencia en `results/e5/`.

```bash
python3 scripts/reproducir_e5.py
python3 scripts/reproducir_e5.py --benchmark gemm_paralelo
```

Los scripts leen el primer bloque de estadísticas (ROI) y escriben en [`results/e5/resumen/`](results/e5/resumen/).

| Carga de trabajo | Archivos generados |
| --- | --- |
| Falso compartido | `metricas_falso_compartido.csv` y `falso_compartido.png` |
| GEMM paralelo | `metricas_gemm_paralelo.csv` y `gemm_coherencia.tex` |

#### Repetir el barrido de GEMM paralelo

Se requieren el compilador cruzado de AArch64 y una instalación de gem5 con soporte ARM y Ruby para ambos protocolos. Ajusta `GEM5_ROOT` y ejecuta el piloto desde la raíz del repositorio. El directorio temporal guarda las corridas nuevas y permite conservar la evidencia publicada.

```bash
export GEM5_ROOT="$HOME/gem5"
bash scripts/build.sh gemm_pthreads
e5_trabajo=$(mktemp -d)

python3 scripts/ejecutar_e5.py --benchmark gemm_paralelo --gem5-all \
  --trabajo "$e5_trabajo" --gemm "$PWD/bin/gemm_pthreads" --piloto --ejecutar
```

`--gem5-all` usa `build/ALL/gem5.opt` dentro de `GEM5_ROOT`. Para builds separados, sustituye esa opción por `--mesi build/ARM_MESI/gem5.opt --moesi build/ARM_MOESI/gem5.opt` y ajusta las rutas a tu instalación. El piloto ejecuta una corrida por protocolo con `N=16` y 2 hilos, comprueba el checksum `-3.4375` y guarda la evidencia en `$e5_trabajo/results/e5_piloto/`.

Cuando pase el piloto, corre las 12 combinaciones y regenera el resumen en el mismo directorio de trabajo.

```bash
python3 scripts/ejecutar_e5.py --benchmark gemm_paralelo --gem5-all \
  --trabajo "$e5_trabajo" --gemm "$PWD/bin/gemm_pthreads" --ejecutar
python3 scripts/reproducir_e5.py --benchmark gemm_paralelo --trabajo "$e5_trabajo"
```

Para ejecutar únicamente una corrida, añade `--corrida ID` al comando del barrido. Los identificadores están en [`scripts/corridas_E5.csv`](scripts/corridas_E5.csv). Por ejemplo, `--corrida gemm_paralelo_moesi_n8_dim64` selecciona MOESI con 8 núcleos y `N=64`. Si la carpeta de una corrida fallida ya existe, renómbrala antes de repetirla. El ejecutor valida el checksum `26.1875` para `N=64` y `-48.75` para `N=128`.

Para publicar evidencia nueva, incluye `comando.txt`, `config.ini`, `gem5_build_info.txt`, `simulacion.log` y `stats.txt` de cada corrida, junto con el CSV y la tabla LaTeX del barrido. Las rutas de resultados están cubiertas por `.gitignore` y requieren `git add -f` al añadir archivos nuevos.
