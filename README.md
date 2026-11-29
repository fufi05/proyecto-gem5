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

Desde la raíz del repositorio, ejecuta este comando con Python 3 y Matplotlib instalado. Usa la evidencia publicada en `results/e5/`.

```bash
python3 scripts/reproducir_e5.py --benchmark todos
```

Los scripts leen el primer bloque de estadísticas (ROI) y escriben en [`results/e5/resumen/`](results/e5/resumen/).

| Carga de trabajo | Archivos generados |
| --- | --- |
| Falso compartido | `metricas_falso_compartido.csv` y `falso_compartido.png` |
| GEMM paralelo | `metricas_gemm_paralelo.csv` y `gemm_coherencia.tex` |

#### Repetir las 24 simulaciones

Se requieren el compilador cruzado `aarch64-linux-gnu-gcc` y una instalación de gem5 con soporte ARM y Ruby para ambos protocolos. El script de compilación usa SCons para generar `libm5.a` si hace falta. Ajusta `GEM5_ROOT` y ejecuta los comandos desde la raíz del repositorio. El directorio temporal guarda las corridas nuevas y conserva la evidencia publicada.

```bash
export GEM5_ROOT="$HOME/gem5"
bash scripts/build.sh false_sharing
bash scripts/build.sh gemm_pthreads
e5_trabajo=$(mktemp -d)

python3 scripts/ejecutar_e5.py --gem5-all --trabajo "$e5_trabajo" \
  --micro "$PWD/bin/false_sharing" --gemm "$PWD/bin/gemm_pthreads" \
  --piloto --ejecutar
```

`--gem5-all` usa `build/ALL/gem5.opt` dentro de `GEM5_ROOT`. Para builds separados, sustituye esa opción en ambos comandos del ejecutor por `--mesi build/ARM_MESI/gem5.opt --moesi build/ARM_MOESI/gem5.opt` y ajusta las rutas a tu instalación. El piloto usa 2 hilos. Comprueba los contadores de `pad` y `nopad` y el checksum de GEMM para `N=16` en ambos protocolos. Guarda la evidencia en `$e5_trabajo/results/e5_piloto/`.

Cuando pase el piloto, ejecuta el barrido completo y regenera los resultados en el mismo directorio de trabajo.

```bash
python3 scripts/ejecutar_e5.py --gem5-all --trabajo "$e5_trabajo" \
  --micro "$PWD/bin/false_sharing" --gemm "$PWD/bin/gemm_pthreads" --ejecutar
python3 scripts/reproducir_e5.py --benchmark todos --trabajo "$e5_trabajo"
```

Para repetir y resumir únicamente las 12 corridas de falso compartido, usa `--benchmark false_sharing` en el ejecutor y en el script de reproducción. Para las 12 de GEMM, usa `--benchmark gemm_paralelo`.

Para ejecutar únicamente una corrida, añade `--corrida ID` al comando del barrido. Los identificadores están en [`scripts/corridas_E5.csv`](scripts/corridas_E5.csv). Por ejemplo, `--corrida gemm_paralelo_moesi_n8_dim64` selecciona MOESI con 8 núcleos y `N=64`. Si la carpeta de una corrida fallida ya existe, renómbrala antes de repetirla. El ejecutor valida el checksum `26.1875` para `N=64` y `-48.75` para `N=128`.

Para publicar evidencia nueva, incluye `comando.txt`, `config.ini`, `gem5_build_info.txt`, `simulacion.log` y `stats.txt` de cada corrida, junto con el CSV y la tabla LaTeX del barrido. Las rutas de resultados están cubiertas por `.gitignore` y requieren `git add -f` al añadir archivos nuevos.
