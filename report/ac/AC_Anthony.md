# Aprendizaje Continuo — Proyecto gem5 GEMM

**Estudiante:** Anthony Villalta  
**Rol técnico en el equipo:** Líder del Experimento 2 (Arquitectura Superescalar — `O3CPU`)

---

## AC1: Diagnóstico de Competencias y Brechas Prioritarias

### 1. Matriz de Autoevaluación Inicial (Semana 1)

| Competencia | Desempeño observable | Nivel Inicial (0–3) | Justificación / Evidencia Inicial |
|---|---|:---:|---|
| 1. Comprensión del problema y modelo de costo | Identifica la pregunta del proyecto (presupuesto $\le 32$), la fórmula de costo y el rol de E1–E6. | 1 | Lectura inicial del enunciado y asignación del rol de líder de E2 (Superescalar). |
| 2. Fundamentos de arquitectura | Explica cómo el ancho de emisión, ROB, IQ, longitud vectorial SVE y coherencia afectan GEMM. | 1 | Conocimiento teórico de segmentación y ejecución fuera de orden visto en clase. |
| 3. Configuración de gem5 | Configura gem5 en modo SE para ARMv8 + SVE: tipo de CPU, ancho, ROB, VL y cachés. | 0 | Sin experiencia previa utilizando el simulador gem5 antes del proyecto. |
| 4. Preparación del entorno | Compila gem5 (contenedor Docker) y cross-compila binarios AArch64 estáticos. | 0 | Sin experiencia previa instalando Docker, scons, Kconfig ni toolchains cruzadas AArch64. |
| 5. Ejecución de simulaciones | Ejecuta los barridos paramétricos y verifica que cada corrida termine con `stats.txt` válido. | 0 | Sin ejecuciones previas en gem5. |
| 6. Programación de cargas de trabajo | Escribe y valida GEMM, y delimita la ROI con `m5_reset_stats()` y `m5_dump_stats()`. | 1 | Conocimiento de programación en C estándar, pero sin uso previo de `libm5.a`. |
| 7. Diseño experimental | Varía una variable a la vez, justifica el barrido y respeta el límite de costo en E6. | 1 | Experiencia básica en laboratorios previos, sin barridos factoriales automatizados en gem5. |
| 8. Recolección de resultados | Extrae de `stats.txt` solo las métricas de la ROI y las organiza en CSV. | 0 | Desconocimiento inicial de la estructura interna de bloques de `stats.txt`. |
| 9. Análisis de métricas | Interpreta IPC, CPI, fallos de caché y bloqueos de ROB/IQ/LSQ con conceptos de arquitectura. | 1 | Base teórica de IPC/CPI, falta relacionarlo con contadores microarquitectónicos de gem5. |
| 10. Diagnóstico y resolución de problemas | Identifica y corrige errores de build, OOM en compilación, autovectorización oculta y aborts de `O3CPU`. | 0 | Sin experiencia previa depurando compilaciones ni backtraces de simuladores en C++. |
| 11. Reproducibilidad y gestión del trabajo | Mantiene repositorio Git, scripts y README de modo que un comando regenere CSV y gráficos. | 2 | Estructura modular del repositorio creada con ramas y Conventional Commits. |
| 12. Colaboración y comunicación técnica | Lidera su experimento (E2), cumple acuerdos, documenta bitácora y redacta en LaTeX IEEE. | 2 | Coordinación inicial del repositorio, división de ramas y estructura modular en LaTeX. |

*(Escala: 0 = No lo ha hecho ni lo conoce; 1 = Lo conoce, pero necesita guía; 2 = Lo aplica con autonomía en casos conocidos; 3 = Lo aplica con dominio, resuelve imprevistos y puede enseñarlo).*

### 2. Brechas Prioritarias (Semana 1)

1. **Brecha 1: Preparar y compilar el entorno gem5 (ARM + Ruby + `libm5.a`) bajo restricciones de hardware local.**  
   *Justificación:* Obtuve nivel 0 en preparación del entorno y diagnóstico. Es crítica porque sin el simulador compilado y `libm5.a` no puedo ejecutar ningún benchmark ni liderar E2.  
   *Meta y fecha:* Compilar `build/ARM_MESI/gem5.opt` usando el contenedor oficial de dependencias de gem5, compilar `libm5.a` con `aarch64-linux-gnu-gcc` y validar la ejecución con un binario estático `hola` en modo SE antes de finalizar la Semana 1.  
   *Evidencia esperada:* Commit hash registrado en `README.md` y archivo `stats.txt` generado.

2. **Brecha 2: Configurar parámetros microarquitectónicos del modelo `O3CPU` e instrumentar la ROI para el Experimento 2 (Superescalar).**  
   *Justificación:* Obtuve nivel 0 en configuración de gem5 y nivel 1 en cargas de trabajo. Como líder de E2, necesito aislar la ROI en C con `m5ops` y dominar cómo escalar coherentemente `fetchWidth`, `decodeWidth`, `renameWidth`, `issueWidth`, `commitWidth` ($\in \{1, 2, 4, 8\}$) y `numROBEntries` ($\in \{32, 64, 192\}$).  
   *Meta y fecha:* Implementar `src/gemm_scalar.c` validado en $N=16$ y el script `scripts/run_e2.sh` que ejecute las 12 combinaciones sobre GEMM ($N=128$) antes del fin de la Semana 2.  
   *Evidencia esperada:* Código `src/gemm_scalar.c`, `Makefile`, `scripts/run_e2.sh` y `stats.txt` válidos de las 12 corridas.

3. **Brecha 3: Extraer e interpretar métricas de saturación de ILP (ocupación de ROB, IQ, LSQ y fallos de caché) desde `stats.txt`.**  
   *Justificación:* Obtuve nivel 0 en recolección de resultados y nivel 1 en análisis. Para responder la pregunta guía de E2 (*"¿Dónde se satura el IPC y por qué?"*), debo extraer solo el primer bloque (ROI) de `stats.txt` y correlacionar `ROBFullEvents`, `IQFullEvents` y `LSQFullEvents` con la jerarquía de memoria.  
   *Meta y fecha:* Construir `scripts/parse_stats.py` y `scripts/plot_e2.py` para exportar `results/e2.csv`, generar `report/figures/e2_superscalar.png` y redactar la sección `report/sections/e2.tex`.  
   *Evidencia esperada:* Archivo `results/e2.csv`, gráfico de saturación y sección en LaTeX.

---

## AC2: Ficha de Vigilancia Tecnológica

### 1. Tecnología Emergente 1: Arm Scalable Matrix Extension (SME / SME2 en ARMv9-A)
- **¿Qué es la tecnología?** Es una extensión arquitectónica introducida por Arm en ARMv9-A que evoluciona sobre SVE2 para acelerar operaciones matriciales densas (como GEMM en inferencia en el borde). Introduce el modo *Streaming SVE* y un banco bidimensional de registros de acumulación matricial (`ZA` tile array) que calcula productos exteriores de vectores (*outer products*) en hardware.
- **¿Por qué importa en el contexto del proyecto?** En nuestro Experimento 2 comprobamos experimentalmente que un núcleo superescalar fuera de orden (`O3CPU`) ejecutando GEMM escalar se satura en $\text{IPC} \approx 1.32$ incluso con $W=8$ y $\text{ROB}=192$, debido a la dependencia verdadera (RAW) del acumulador `sum` y la saturación de la cola de cargas (`LSQFullEvents = 12,896`). SME resuelve este cuello de botella sin aumentar el ancho superescalar $W$: reemplaza miles de instrucciones escalares en el ROB por operaciones matriciales sobre bloques en `ZA`, maximizando la reutilización de datos frente a la caché L1D.
- **¿Cómo contribuye a mi aprendizaje?** Explica por qué los procesadores modernos para inferencia en el borde mantienen anchos superescalares moderados ($W=2$ o $4$) acoplados a motores vectoriales/matriciales en lugar de escalar a $W=8$, cuyo costo en hardware crece cuadráticamente en la lógica de renombramiento y *wakeup/select*.
- **Fuentes confiables:**
  1. Arm Ltd., *"Arm Scalable Matrix Extension (SME) Introduction"*, Arm Developer Documentation, 2024. Disponible en: https://developer.arm.com/Architectures/Scalable%20Matrix%20Extension
  2. N. Stephens et al., *"The ARM Scalable Vector Extension"*, IEEE Micro, vol. 37, no. 2, pp. 26–39, 2017, doi: 10.1109/MM.2017.35.

### 2. Tecnología Emergente 2: Sistema de Configuración Kconfig y `gem5-stdlib` en gem5 (v23.1–v25+)
- **¿Qué es la tecnología?** Es la nueva arquitectura de configuración y compilación de gem5 que reemplazó las banderas antiguas de SCons (`--default=ARM`) por el sistema **Kconfig** (similar al kernel de Linux, permitiendo habilitar protocolos Ruby e ISAs mediante `scons defconfig` y `scons setconfig`) y la biblioteca de componentes modulares `gem5-stdlib`.
- **¿Por qué importa en el contexto del proyecto?** Al compilar la versión actual de gem5, el comando histórico del enunciado falló con `Error: No config found, and no implicit config recognized`. Comprender la migración a Kconfig nos permitió configurar `build/ARM_MESI` con `RUBY_PROTOCOL_MESI_Two_Level=y`, y analizar el modelo `BaseO3CPU` nos permitió diagnosticar la aserción en `gem5::o3::LSQUnit::completeDataAccess` cuando respuestas asíncronas de caché colisionaban con un `wbWidth` reducido.
- **¿Cómo contribuye a mi aprendizaje?** Desarrolló mi capacidad para contrastar documentación histórica con las notas de versión actuales (*Release Notes*) y el código fuente C++ del simulador.
- **Fuentes confiables:**
  1. J. Lowe-Power et al., *"The gem5 Simulator: Version 20.0+"*, arXiv:2007.03152 [cs.AR], y gem5 Release Notes (v23.1–v25.0). Disponible en: https://www.gem5.org/blog/
  2. Documentación oficial del modelo `O3CPU` de gem5: https://www.gem5.org/documentation/general_docs/cpu_models/O3CPU

### 3. Recursos de Aprendizaje Seleccionados
1. **Recurso práctico:** *gem5 Bootcamp & Learning gem5* (https://bootcamp.gem5.org/ y https://www.gem5.org/documentation/learning_gem5/part1/gem5_stats/). Utilizado para dominar la estructura de `stats.txt`, el aislamiento de la ROI con `libm5.a` y los contadores de bloqueo de `O3CPU`.
2. **Recurso teórico:** J. E. Smith y G. S. Sohi, *"The Microarchitecture of Superscalar Processors"*, Proceedings of the IEEE, vol. 83, no. 12, pp. 1609–1624, Dec. 1995, doi: 10.1109/5.476078. Utilizado para fundamentar la interacción entre el ancho de emisión, la ventana de instrucciones (ROB) y la cola de carga/almacenamiento (LSQ).

---

## AC3: Bitácora de Aprendizaje Semanal

*(Se documentan explícitamente 4 estrategias de aprendizaje distintas: **[E1] Documentación oficial y notas de versión**, **[E2] Diagnóstico asistido por IA verificado en consola**, **[E3] Desarrollo guiado por pruebas (TDD) e inspección de compilador**, y **[E4] Experimentación factorial y análisis de backtraces/contadores**).*

| Semana | Necesidad (Brecha asociada) | Estrategia y Acción realizada | Tiempo | Resultado obtenido | Evidencia verificable |
|---|---|---|---:|---|---|
| Semana 1 | Brecha 1: Preparación del entorno gem5 y control de memoria en Docker | **[E1] Documentación oficial + [E2] Diagnóstico con IA:** Instalación de `gcc-aarch64-linux-gnu` (v13.3.0) y Docker en Ubuntu 24.04. El comando antiguo `--default=ARM` falló por la migración a Kconfig y `-j8` colapsó el entorno gráfico por agotamiento de los 16 GB de RAM. Se aplicó `scons defconfig`/`setconfig` limitando el contenedor a `--memory="10g"`, `--cpus="4"` y `-j3`, y se compiló `libm5.a` nativamente con `scons`. | 2.5 h | Compilación estable de `build/ARM_MESI/gem5.opt` en ~13 min incrementales sin saturar la RAM y generación de `util/m5/build/arm64/out/libm5.a`. | Commit hash de gem5 y modelos de CPU documentados en `README.md`. |
| Semana 1 | Brecha 1: Validación funcional de gem5 en modo SE | **[E3] Práctica experimental verificada:** Creación de programa `hola.c`, compilación estática AArch64 (`-O2 -static`), verificación de tipos de CPU (`--list-cpu-types`) y simulación en modo SE. | 0.5 h | Ejecución exitosa en ARMv8 imprimiendo en consola y generando estadísticas válidas (`simTicks = 46488000`, `simSeconds = 0.000046`). | Registro de verificación del Paso 3 en `README.md`. |
| Semana 1 | Brecha 2: Instrumentación de ROI con `m5ops` y control de compilación escalar | **[E3] Desarrollo guiado por pruebas (TDD) e inspección de GCC 13:** Implementación de `src/gemm_scalar.c` con `m5_reset_stats()` y `m5_dump_stats()`. Se detectó que GCC 13 activa autovectorización NEON en `-O2`, por lo que se forzó `-fno-tree-vectorize -fno-tree-slp-vectorize` en el `Makefile`. Validación con $N=16$ en nativo y en gem5. | 1.0 h | Resultado numérico exacto (`C[0]=35.3125, C[N*N-1]=36.3438`) y confirmación de 2 bloques en `stats.txt` (líneas 2 y 629), aislando el bucle GEMM en el bloque 1. | Archivos `src/gemm_scalar.c` y `Makefile` en el repositorio. |
| Semana 2 | Brecha 3: Extracción automatizada de métricas de la ROI | **[E3] Scripting modular en Python:** Desarrollo de `scripts/parse_stats.py` para leer únicamente hasta el primer `End Simulation Statistics`, rellenar con `"0"` los contadores omitidos por gem5 cuando valen cero, y exportar IPC, CPI, fallos L1D/L2 y eventos `ROBFullEvents`, `IQFullEvents` y `LSQFullEvents`. | 1.0 h | Parser validado que genera tablas CSV limpias directamente desde los directorios de salida de gem5. | Archivo `scripts/parse_stats.py`. |
| Semana 2 | Brecha 2: Barrido factorial de E2 ($4 \times 3$) y depuración de `LSQUnit` | **[E4] Diseño experimental factorial y depuración de backtrace C++:** En la primera corrida de `scripts/run_e2.sh`, 4 configuraciones ($W=1$ y $W=2,\text{ROB}=192$) abortaron con `core dumped`. Al inspeccionar `sim.log`, se identificó el símbolo `_ZN4gem52o37LSQUnit18completeDataAccessEPNS_6PacketE` causado por haber reducido `wbWidth`. Se eliminó `wbWidth` y `dispatchWidth`, ajustando solo los 6 parámetros del Paso 7. | 1.5 h | Las 12 configuraciones completaron exactamente $12\,747\,785$ instrucciones en la ROI, generando `results/e2.csv` completo. | Archivos `scripts/run_e2.sh` y `results/e2.csv`. |
| Semana 3 | Brecha 3: Análisis microarquitectónico de saturación en E2 y visualización | **[E1] Lectura de Smith & Sohi (1995) + [E4] Análisis cuantitativo con Matplotlib:** Desarrollo de `scripts/plot_e2.py` y contraste de los contadores de bloqueo frente a la teoría superescalar. | 1.5 h | Se demostró que el IPC se satura en $W=2$ ($\text{IPC}=1.294$ con $\text{ROB}=192$, ganando solo $+2.1\%$ al subir a $W=8$). Se probó la migración del cuello de botella desde `ROBFullEvents` ($3.40\text{M}$ en $\text{ROB}=32$) hacia la cadena RAW del acumulador y `LSQFullEvents` ($12\,896$ en $\text{ROB}=192$). | Gráfico `report/figures/e2_superscalar.png`. |
| Semana 4 | Brecha 3: Integración con la línea base común (`gem5-stdlib`), análisis de desenrollado y síntesis en LaTeX IEEE | **[E3] Adaptación de parser + [E4] Contraste experimental de kernels:** Al integrar con E1/E3 (`configs/arm_se.py`, L1 de $32\text{ KiB}$ y L2 de $512\text{ KiB}$), se extendió `scripts/parse_stats.py` para soportar la jerarquía `board.processor.cores.core` y extraer las 48 configuraciones de `scalar` y `scalar_unroll` ($N=64$ y $N=128$). Se contrastó en `report/sections/e2.tex` la serialización de `scalar` ($\text{IPC} \approx 0.88$), el kernel `i-j-k` con acumulador ($\text{IPC} = 1.29\text{--}1.32$) y el escalamiento con `scalar_unroll` ($\text{IPC} = 1.91\text{--}1.97$ en $W=2$, $2.56\text{--}2.67$ en $W=4$ y saturación en $W=8$ con $+5.5\%$ por `IQFullEvents = 1,415` y `LSQFullEvents = 4,838`). | 1.5 h | Tabla `results/e2.csv` (48 corridas), figura `report/figures/e2_superscalar.png` y sección `report/sections/e2.tex` 100% alineadas con E1, E3 y E6. | Archivos `scripts/parse_stats.py`, `results/e2.csv`, `report/figures/e2_superscalar.png` y `report/sections/e2.tex`. |

> **Declaración de uso y verificación de IA generativa (Sección 6):** Se utilizó asistencia de IA generativa como par de ingeniería para diagnosticar cambios de versión en el sistema de compilación Kconfig de gem5, interpretar trazas de símbolos C++ (*backtraces*) y estructurar scripts de extracción/graficación. Cada comando, parámetro microarquitectónico y resultado numérico fue ejecutado, verificado y contrastado empíricamente mediante simulaciones propias en gem5 y validación contra los archivos `stats.txt` y `sim.log`.

---

## AC4: Reflexión Crítica Individual

### 1. Contraste entre el Diagnóstico Inicial y el Estado Final (Semana 1 vs. Semana 4)

| Competencia | Nivel Inicial | Nivel Final | Cambio ($\Delta$) | Evidencia concreta que sustenta el nivel final alcanzado |
|---|:---:|:---:|:---:|---|
| 1. Comprensión del problema y modelo de costo | 1 | 3 | **+2** | Demostré en `e2.tex` por qué $W=8$ ($4.0$ unidades/núcleo) es ineficiente en costo-rendimiento ($+2.1\%$ en kernel con acumulador y $+5.5\%$ en `scalar_unroll` frente a $W=4$), justificando priorizar $W \in \{2, 4\}$ en E6. |
| 2. Fundamentos de arquitectura | 1 | 3 | **+2** | Expliqué con datos reales la transición del cuello de botella entre ancho de tubería ($W=1$), capacidad del ROB ($\text{ROB} \in \{32,64\}$), dependencia RAW sobre registros acumuladores y saturación de colas IQ/LSQ ($\text{ROB}=192$). |
| 3. Configuración de gem5 | 0 | 3 | **+3** | Configuré `O3CPU` con jerarquía clásica L1D/L2 y barrido paramétrico de 6 variables microarquitectónicas en `scripts/run_e2.sh`, e integré resultados con `configs/arm_se.py`. |
| 4. Preparación del entorno | 0 | 3 | **+3** | Compilé `build/ARM_MESI/gem5.opt` mediante Kconfig en Docker con límites de recursos y `libm5.a` con la toolchain cruzada `aarch64-linux-gnu-gcc` 13.3.0. |
| 5. Ejecución de simulaciones | 0 | 3 | **+3** | Ejecuté y validé las 12 corridas del kernel `i-j-k` ($12\,747\,785$ instrucciones en la ROI) e integré las 48 corridas de la base común (`scalar` y `scalar_unroll`, $N=64$ y $N=128$). |
| 6. Programación de cargas de trabajo | 1 | 3 | **+2** | Implementé `src/gemm_scalar.c` con aislamiento de ROI (`m5_reset_stats`/`m5_dump_stats`), compilación dual nativa/ARM y bloqueo de autovectorización NEON. |
| 7. Diseño experimental | 1 | 3 | **+2** | Diseñé y analicé el experimento factorial $4 \times 3$ contrastando el efecto del orden de bucles (`i-j-k` vs. `i-k-j`) y del desenrollado (`scalar_unroll`) sobre el ILP disponible. |
| 8. Recolección de resultados | 0 | 3 | **+3** | Construí `scripts/parse_stats.py` con soporte dual para jerarquías `system.cpu` y `board.processor.cores.core` (`gem5-stdlib`), aislando estrictamente el primer bloque (ROI) de `stats.txt`. |
| 9. Análisis de métricas | 1 | 3 | **+2** | Correlacioné fallos L1D, `ROBFullEvents` (hasta $5.01\text{M}$ en `scalar` y $3.01\text{M}$ en `scalar_unroll`), `IQFullEvents` ($1\,415$) y `LSQFullEvents` ($4\,838$ y $12\,896$) con la saturación del IPC. |
| 10. Diagnóstico y resolución de problemas | 0 | 3 | **+3** | Resolví 4 problemas reales: error Kconfig (`No config found`), colapso OOM en `-j8`, aborto C++ en `LSQUnit::completeDataAccess` por `wbWidth` y diferencias de prefijos en `stats.txt`. |
| 11. Reproducibilidad y gestión del trabajo | 2 | 3 | **+1** | Automatización reproducible con `scripts/parse_stats.py` y `scripts/plot_e2.py` que regeneran `results/e2.csv` y `report/figures/e2_superscalar.png`. |
| 12. Colaboración y comunicación técnica | 2 | 3 | **+1** | Desacoplamiento modular en `AC_Anthony.md` y `report/sections/e2.tex`, y alineación metodológica de E2 con la línea base común de E1, E3 y E6. |

### 2. Evaluación Crítica de la Eficacia de las Estrategias de Aprendizaje

Siguiendo el ciclo reflexivo de Gibbs (1988), evalúo qué funcionó y qué no funcionó en las estrategias aplicadas durante las 4 semanas:

1. **Estrategia que NO funcionó al inicio — Ejecución directa de comandos de referencia sin verificar cambios de versión ni límites de hardware:**  
   Al inicio de la Semana 1 intenté ejecutar literalmente el comando `scons ... -j$(nproc) --default=ARM` del enunciado. Esto falló dos veces: primero porque gem5 eliminó `--default=ARM` al migrar a Kconfig, y segundo porque en mi procesador de 16 hilos con 16 GB de RAM, lanzar varios procesos de `g++` sobre los decodificadores autogenerados de ARM desbordó la memoria física y colapsó la sesión gráfica de Ubuntu.
2. **Estrategia altamente eficaz 1 — Diagnóstico asistido por IA combinado con verificación empírica en consola y logs (`sim.log`):**  
   En lugar de usar la IA para generar texto a ciegas, la utilicé como par de ingeniería para interpretar errores específicos de consola y *backtraces* de C++. Esta estrategia demostró ser sumamente eficaz cuando 4 de las 12 corridas de E2 abortaron: al inspeccionar con `tail` el archivo `sim.log` y analizar el símbolo `_ZN4gem52o37LSQUnit18completeDataAccessEPNS_6PacketE`, identificamos en minutos que reducir `wbWidth` provocaba una violación de aserción cuando las respuestas asíncronas de la caché L1D coincidían con escrituras del ALU.
3. **Estrategia altamente eficaz 2 — Desarrollo guiado por pruebas (TDD) y aislamiento con directivas de preprocesador (`#ifdef GEM5`):**  
   Diseñar `src/gemm_scalar.c` para que pudiera compilarse tanto en `x86_64` nativo como en `AArch64` con `libm5.a` permitió validar la exactitud matemática con $N=16$ en menos de un segundo antes de lanzar simulaciones largas. Asimismo, revisar el comportamiento de GCC 13 permitió descubrir y desactivar la autovectorización NEON oculta en `-O2` (`-fno-tree-vectorize`), evitando que datos vectorizados contaminaran un experimento escalar.
4. **Estrategia altamente eficaz 3 — Contraste de literatura fundamental (Smith & Sohi, 1995) contra contadores de hardware:**  
   Leer la teoría de procesadores superescalares mientras observaba los valores reales de `ROBFullEvents` y `LSQFullEvents` en `results/e2.csv` transformó conceptos abstractos de clase en diagnósticos cuantitativos precisos.

### 3. Plan de Mejora Transferible ante una Próxima Tecnología Nueva

Si mañana debo enfrentarme a otro simulador complejo o arquitectura desconocida (por ejemplo, Verilator, QEMU o aceleradores RISC-V RVV), aplicaré tres cambios metodológicos desde el Día 1:
1. **Perfilado previo de recursos y contenedorización limitada:** Antes de compilar cualquier proyecto grande en C++, impondré límites explícitos de memoria y CPU en el contenedor (`--memory` y `--cpus`) calculando una reserva mínima de 2.5 GB de RAM por hilo de compilación.
2. **Verificación de versión y banderas del compilador antes de medir rendimiento:** Verificaré las notas de versión (*Release Notes*) de la herramienta respecto a cualquier tutorial y comprobaré con banderas de diagnóstico (o desensamblado `objdump -d`) qué optimizaciones activa el compilador por defecto.
3. **Arquitectura de repositorio sin archivos monolíticos compartidos:** Desde el primer commit estructuraré tanto el código como la documentación en módulos independientes por integrante (`sections/e2.tex`, `AC_Anthony.md`), previniendo bloqueos y conflictos de integración en el equipo.