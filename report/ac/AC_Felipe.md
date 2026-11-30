# Aprendizaje continuo Proyecto GEM5

## Integrante: Felipe Sánchez Segura (2023083272)

## AC1
### Matriz de competencias

Esta matriz registra únicamente la autoevaluación inicial de Felipe, con la escala al final. En "Evidencia" se registra una tarea, resultado o aporte que sustente la valoración.

| Competencia | Desempeño observable | Felipe (0–3) | Evidencia inicial/Justificación |
|---|---|:-:|---|
| Comprensión del problema y modelo de costo | Identifica la pregunta del proyecto (mejor combinación de núcleos, ancho, VL y protocolo con presupuesto de 32 unidades), la fórmula de costo y el rol de E1–E6. | 1 |  Lectura del enunciado del proyecto.|
| Fundamentos de arquitectura | Explica cómo el ancho de emisión, el ROB, la IQ, la longitud vectorial SVE y la coherencia (MESI/MOESI) afectan el rendimiento de GEMM. | 1 | Conocimiento teórico de las clases |
| Configuración de gem5 | Configura gem5 en modo SE para ARMv8 + SVE: tipo de CPU (TimingSimple, Minor, O3), ancho, ROB, VL, jerarquía clásica o Ruby y número de núcleos. | 1 | Un vistazo pequeño a la práctica de caché gem5|
| Preparación del entorno | Compila gem5 (contenedor Docker con MESI_Two_Level y MOESI_CMP_directory) y cross-compila binarios AArch64 estáticos. | 0 | Sin experiencia previa |
| Ejecución de simulaciones | Ejecuta los barridos de E1–E5 y verifica que cada corrida termine con `stats.txt` válido. | 0 |Sin experiencia previa |
| Programación de cargas de trabajo (GEMM y SVE) | Escribe y valida GEMM (N = 64 y 128) escalar y con SVE, delimita la ROI con `m5_reset_stats()` y `m5_dump_stats()`, y prepara el microbenchmark de falso compartido. | 0 | Sin experiencia previa|
| Diseño experimental | Varía una variable a la vez (ancho, ROB, VL, núcleos, protocolo, relleno), justifica el barrido y respeta el límite de costo en E6. | 0 | Sin experiencia previa|
| Recolección de resultados | Extrae de `stats.txt` solo las métricas de la ROI y las organiza en CSV por experimento. | 0 | Sin experiencia previa|
| Análisis de métricas | Interpreta IPC, CPI, speedup, eficiencia, fallos de caché e invalidaciones, y explica las tendencias con conceptos de arquitectura y la ley de Amdahl. | 0 |Sin experiencia previa |
| Diagnóstico y resolución de problemas | Identifica y corrige fallos típicos: errores de build, instrucciones SVE no soportadas, estadísticas contaminadas por la inicialización, errores de Ruby. | 0 |Sin experiencia previa |
| Reproducibilidad y gestión del trabajo | Mantiene repositorio Git, scripts y README de modo que un comando regenere CSV y gráficos de cada experimento. | 2 | Experiencia previa en pro|
| Colaboración y comunicación técnica | Lidera su experimento (E2–E5), cumple acuerdos, documenta en la bitácora y expone con dominio su parte del video. | 2 | |

### Escala

| Nivel | Descripción |
|:-:|---|
| 0 | No lo ha hecho ni lo conoce |
| 1 | Lo conoce, pero necesita guía para aplicarlo |
| 2 | Lo aplica con autonomía en casos conocidos |
| 3 | Lo aplica con dominio, resuelve imprevistos y puede enseñarlo |

### Brechas prioritarias
1. **Configurar y compilar el entorno gem5 ARM + SVE.** Es la brecha más urgente porque sin el entorno no se puede correr ningún experimento y es parte del entregable de la semana 1. Para cerrarla, investigaré entre la documentación de gem5 y buscaré guía para configurar el docker y el entorno en mi máquina. Para evaluar el cumplimiento de esta brecha, ejecutaré un "hola mundo" en modo SE.

2. **Escribir y validar GEMM escalar y con SVE.** Sin este kernel no se pueden hacer E1, E3 ni E6. Para cerrarla, escribiré GEMM con N = 64 compilado de forma estática para AArch64, delimitaré la región de interés con `m5_reset_stats()` y `m5_dump_stats()`, y comprobaré que el resultado coincida con la versión escalar. La evidencia será el código fuente y la comparación de salidas.

3. **Ejecutar simulaciones y diseñar barridos controlados.** Esta brecha habilita E1 y, después, E2 a E5. Para cerrarla, completaré E1 con TimingSimple, Minor y O3, y exportaré a un CSV con las métricas relevantes. La evidencia será el CSV y el script de extracción.

## AC2

| # | Tecnología emergente | Por qué importa para el proyecto | Recurso de aprendizaje | ¿Cómo lo usaré?|
|:-:|---|---|---|---|
| 1 | Biblioteca estándar de gem5, gem5 Resources, Suite y MultiSim | Permite armar configuraciones con componentes ya probados y lanzar varias simulaciones en paralelo desde un solo script | Tutorial de la biblioteca estándar de gem5 (CS 433, Illinois) | Escribiré los scripts necesarios para simular la arquitectura y responder a la pregunta del proyecto |
| 2 | Extensión matricial de Arm (SME) en gem5 | SME apunta a operaciones matriciales como GEMM y es la continuación natural de SVE | Notas de versión de gem5 y documentación de Arm sobre SME | Escribiré scripts usando esta extensión y mediré las métricas necesarias para su análisis|
| 3 | Agentes de IA para exploración del espacio de diseño | Automatizan la búsqueda de configuraciones bajo restricciones de costo, como el E6 |  Artículo "gem5 Co-Pilot" (arXiv 2510.19577) | Investigación y automatización de tareas |

**Fuentes.**
- Pai et al., "Toward Reproducible and Standardized Computer Architecture Simulation with gem5", ISPASS 2026: https://arch.cs.ucdavis.edu/simulation/2026/05/26/gem5-resources.html
- Versión en arXiv: https://arxiv.org/abs/2512.13479
- Documentación del módulo MultiSim: https://www.gem5.org/documentation/general_docs/stdlib_api/gem5.utils.multisim.multisim.html
- Tutorial de la biblioteca estándar (CS 433, Illinois): https://courses.grainger.illinois.edu/cs433/gem5/part1/cache_config
- Notas de versión de gem5 (sección de mejoras de la ISA Arm): https://gem5.googlesource.com/public/gem5/+show/refs/heads/master/RELEASE-NOTES.md
- Documentación de Arm sobre SME: https://developer.arm.com/documentation/ddi0616/latest
- Fu, Manley y Alian, "gem5 Co-Pilot: AI Assistant Agent for Architectural Design Space Exploration", 2025: https://arxiv.org/abs/2510.19577

## AC3: Bitácora de aprendizaje semanal

La bitácora se reconstruyó retrospectivamente a partir de los archivos del proyecto y del borrador de trabajo; no se conservaron fechas ni totales de horas por semana. La duración indicada es la estimación compartida por mi: aproximadamente 2,5 horas por día activo, sin inferir cuántos días se trabajó. A lo largo de las cuatro semanas se recurrió a tres tipos de estrategia: consulta de documentación técnica, pruebas prácticas/experimentación incremental y diagnóstico iterativo con revisión de logs y datos. La distribución sigue el cronograma del enunciado y no sustituye un registro contemporáneo.

| Semana | Necesidad de aprendizaje | Acción y estrategia | Tiempo | Resultado | Evidencia |
|---|---|---|---|---|---|
| 1 | Preparar el entorno ARM/gem5 y reconocer cambios entre las instrucciones del proyecto y la versión instalada. | **Documentación y prueba incremental:** revisé el enunciado y la documentación pertinente a gem5; configuré el flujo de compilación cruzada y probé los binarios auxiliares antes de avanzar a corridas más complejas. | ≈2,5 h por día activo; total semanal no registrado. | Quedó disponible un flujo para compilar y ejecutar cargas ARM en modo SE, junto con una configuración parametrizable para CPU, núcleos, ancho, ROB y VL. | [`configs/arm_se.py`](../../configs/arm_se.py), [`scripts/build.sh`](../../scripts/build.sh), [`results/hello/`](../../results/hello/) |
| 2 | Entender el efecto de CPU, ancho, ROB y SVE, y aislar las estadísticas de la región de interés. | **Experimentación y diagnóstico por logs:** ejecuté y comparé E1–E3, contrasté los CSV con `stats.txt` y, ante el fallo de `TimeBuffer` descrito en el registro técnico, probé configuraciones hasta fijar `wbWidth` en 8. La causa interna no se considera demostrada. | ≈2,5 h por día activo; total semanal no registrado. | Se obtuvieron tablas y análisis sobre línea base, ancho/ROB y VL, separando observaciones de hipótesis. | [`results/e1.csv`](../../results/e1.csv), [`results/e3.csv`](../../results/e3.csv), [`sections/e1.tex`](../sections/e1.tex), [`sections/e2.tex`](../sections/e2.tex), [`sections/e3.tex`](../sections/e3.tex) |
| 3 | Comparar el rendimiento de una solución vectorial con una paralela, sin confundir los resultados del equipo con la contribución individual. | **Experimentación cuantitativa y verificación automatizada:** revisé los resultados grupales disponibles de E4/E5 y trabajé en E6 para N=128 con siete propuestas. Los scripts comprueban checksum y bloque de estadísticas; la IA ayudó a automatizar y revisar esta etapa. | ≈2,5 h por día activo; total semanal no registrado. | El CSV conserva las siete propuestas. Los datos de E4/E5 se identifican como grupales; no se atribuye su ejecución individual. | [`results/e5/resumen/`](../../results/e5/resumen/), [`results/e6.csv`](../../results/e6.csv), [`scripts/run_e6.sh`](../../scripts/run_e6.sh), [`scripts/parse_e6.py`](../../scripts/parse_e6.py) |
| 4 | Sintetizar resultados y valorar qué estrategias de aprendizaje fueron útiles y qué queda pendiente. | **Síntesis y contraste de fuentes:** integré la síntesis de E1–E3 y E6 con sus tablas y figuras; revisé referencias y el flujo de edición LaTeX frente a los artefactos, no solo a sugerencias de IA. | ≈2,5 h por día activo; total semanal no registrado. | El informe contiene secciones experimentales y figuras. No se encontró registro fechado de exposición final ni evidencia de todas las comprobaciones de entrega. | [`main.tex`](../main.tex), [`sections/e6.tex`](../sections/e6.tex), [`figures/`](../figures/) |

**Declaración de uso de IA.** Se utilizó Claude (Anthropic) como apoyo en la guía y en borradores previos; Copilot ayudó a revisar código, automatizar y analizar E6, y organizar/redactar partes del informe y esta bitácora. E6 contó con esa asistencia y no se presenta como demostración independiente de autonomía.  Los registros disponibles sí muestran checksum correcto y estadísticas completas.

[PENDIENTE: fechas reales, horas por semana y evidencias comprobadas por Felipe.]

## AC4: Reflexión crítica individual

La columna resume inicio y cierre propuesto. No asigno nivel 3: la evidencia no demuestra dominio autónomo ni capacidad de enseñar; parte del trabajo tuvo guía o asistencia de IA.

| Competencia | Nivel inicial → final propuesto | Evidencia breve |
|---|:---:|---|
| Comprensión del problema y costo | 1 → 2 | Modelo y trade-offs de E6, [`sections/e6.tex`](../sections/e6.tex). |
| Fundamentos de arquitectura | 1 → 2 | Análisis de ancho, ROB, SVE y memoria, E1–E3. |
| Configuración de gem5 | 1 → 2 | Parámetros de CPU, núcleos y VL, [`arm_se.py`](../../configs/arm_se.py). |
| Preparación del entorno | 0 → 2 | Compilación cruzada; gem5 ya estaba disponible, [`build.sh`](../../scripts/build.sh). |
| Ejecución de simulaciones | 0 → 2 | Resultados E1/E3/E6; E6 asistido, E4/E5 grupales. |
| Programación de cargas GEMM/SVE | 0 → 1 | Kernels y compilación disponibles; autoría independiente no acreditada. |
| Diseño experimental | 0 → 2 | Barridos E1–E3 y siete propuestas E6. |
| Recolección de resultados | 0 → 2 | [`parse_stats.py`](../../scripts/parse_stats.py), [`parse_e6.py`](../../scripts/parse_e6.py), CSV. |
| Análisis de métricas | 0 → 2 | Ciclos/MAC, speedup y rendimiento/costo en el informe. |
| Diagnóstico y resolución | 0 → 2 | Registros de `TimeBuffer` y LaTeX; causa de `TimeBuffer` no verificada. |
| Reproducibilidad y gestión | 2 → 2 | Scripts, CSV y figuras; no hay un comando único para todo. |
| Colaboración y comunicación | 2 → 2 | Informe modular |

La documentación y el contraste de versiones fueron eficaces; copiar comandos antiguos sin comprobar la versión no lo fue. Las pruebas incrementales y la validación con logs, CSV y checksums fueron las estrategias más sólidas. El análisis cuantitativo permitió comparar diseños, aunque en E6 ancho y VL cambian juntos. La IA agilizó diagnóstico y redacción, pero no sustituye la verificación: su participación en E6 limita lo que esa corrida demuestra sobre mi autonomía.

Ante una tecnología nueva, verificaría primero versión y dependencias, probaría un caso mínimo y luego cambiaría una variable por vez. Registraría semanalmente fecha, tiempo total, comando, resultado y responsable; separaría aportes individuales y grupales; reproduciría personalmente los resultados asistidos; y reservaría tiempo para compilar, revisar referencias y preparar la exposición.

### Guion de reflexión para 2 minutos de video

1. **Diagnóstico inicial (30 s):** presentar el nivel inicial por competencia y señalar como brechas principales el entorno gem5, GEMM/SVE y la ejecución autónoma de barridos.
2. **Diagnóstico final (30 s):** comparar los niveles iniciales y finales de AC1/AC4, sin atribuir ejecuciones grupales como trabajo individual.
3. **Estrategias útiles y fallidas (30 s):** explicar que los casos mínimos, los checksums y la lectura de `stats.txt` ayudaron; copiar comandos sin comprobar la versión no fue efectivo.
4. **Mejora transferible (30 s):** registrar fecha, hora, comando, responsable y resultado después de cada prueba; aislar una variable por barrido y verificar el artefacto antes de continuar.
