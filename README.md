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

### Experimento 1: línea base de CPU

Desde la raíz del repositorio:

```bash
export GEM5_ROOT=/ruta/a/gem5
bash scripts/run_e1.sh
```

Regenera `results/e1.csv` y las figuras `report/figures/fig1_e1_cpu.{pdf,png}` y
`report/figures/fig4_ciclos_fallos_l1.{pdf,png}`. Las corridas usan
`N=64,128`, CPU `TimingSimple`, `Minor` y `O3`, ancho 8 y ROB 192.
Tiempo aproximado: `[PENDIENTE: medición del usuario]`.

### Experimento 2: arquitectura superescalar

E2 reutiliza el barrido ya generado por E3 y no inicia nuevas simulaciones:

```bash
bash scripts/run_e2.sh
```

Regenera `results/e2.csv` y `report/figures/e2_superscalar.png` a partir de
las corridas comunes de `scalar` y `scalar_unroll` para `N=64,128`,
`W=1,2,4,8` y `ROB=32,64,192`.

### Experimento 3: barrido de ancho, ROB y SVE

Desde la raíz del repositorio:

```bash
export GEM5_ROOT=/ruta/a/gem5
bash scripts/run_e3.sh
```

Regenera `results/e3.csv` y las figuras
`fig2_ipc_ancho_rob`, `fig3_speedup_sve` y `fig4_ciclos_fallos_l1`
en PDF y PNG dentro de `report/figures/`. El barrido usa escalar original,
escalar desenrollado y SVE con `N=64,128`, `W=1,2,4,8`, `ROB=32,64,192`
y `VL=128,256,512,1024`. Tiempo aproximado:
`[PENDIENTE: medición del usuario]`.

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
| Falso compartido (12 corridas) | [CSV publicado](results/e5/resumen/metricas_falso_compartido.csv) y [figura](results/e5/resumen/falso_compartido.png) |
| GEMM paralelo (12 corridas) | [CSV publicado](results/e5/resumen/metricas_gemm_paralelo.csv) y [tabla LaTeX](results/e5/resumen/gemm_coherencia.tex) |

Usa los dos CSV de esta tabla para consultar los resultados de las 24 corridas verificadas. El archivo [`scripts/corridas_E5.csv`](scripts/corridas_E5.csv) sirve como matriz de entrada del ejecutor.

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

#### Recuperar corridas y publicar evidencia

Si el barrido se interrumpe, renombra la carpeta de la corrida fallida para conservar su registro. Añade `--corrida ID` al comando del barrido para repetir únicamente esa corrida. Puedes repetir la opción para incluir las corridas faltantes. Por ejemplo, `--corrida gemm_paralelo_moesi_n8_dim64` selecciona GEMM con MOESI, 8 núcleos y `N=64`. El ejecutor valida el checksum `26.1875` para `N=64` y `-48.75` para `N=128`.

Al publicar evidencia nueva, incluye `comando.txt`, `config.ini`, `gem5_build_info.txt`, `simulacion.log` y `stats.txt` de cada corrida, además de los CSV, la figura y la tabla generados. Las rutas de resultados están cubiertas por `.gitignore` y requieren `git add -f` al incorporar archivos nuevos.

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
Para ejecutar únicamente una corrida, añade `--corrida ID` al comando del barrido. Los identificadores están en [`scripts/corridas_E5.csv`](scripts/corridas_E5.csv). Por ejemplo, `--corrida gemm_paralelo_moesi_n8_dim64` selecciona MOESI con 8 núcleos y `N=64`. Si la carpeta de una corrida fallida ya existe, renómbrala antes de repetirla. El ejecutor valida el checksum `26.1875` para `N=64` y `-48.75` para `N=128`.

Para publicar evidencia nueva, incluye `comando.txt`, `config.ini`, `gem5_build_info.txt`, `simulacion.log` y `stats.txt` de cada corrida, junto con el CSV y la tabla LaTeX del barrido. Las rutas de resultados están cubiertas por `.gitignore` y requieren `git add -f` al añadir archivos nuevos.
