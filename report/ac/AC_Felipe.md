# Aprendizaje Continuo — Proyecto gem5 GEMM

**Estudiante:** Felipe Sánchez Segura
**Carné:** 2023083272

---

## AC1: Diagnóstico de Competencias y Brechas Prioritarias

### 1. Matriz de Autoevaluación Inicial (Semana 1)

| Competencia | Desempeño observable | Nivel Inicial (0–3) | Justificación / Evidencia Inicial |
|---|---|:---:|---|
| 1. Comprensión del problema y modelo de costo | Identifica la pregunta del proyecto (mejor combinación de núcleos, ancho, VL y protocolo con presupuesto de 32 unidades), la fórmula de costo y el rol de E1–E6. | 1 | Lectura inicial del enunciado del proyecto y comprensión general de los resultados esperados. |
| 2. Fundamentos de arquitectura | Explica cómo el ancho de emisión, el ROB, la IQ, la longitud vectorial SVE y la coherencia (MESI/MOESI) afectan el rendimiento de GEMM. | 1 | Conocimiento teórico adquirido en las clases del curso; pendiente relacionarlo con contadores reales de gem5. |
| 3. Configuración de gem5 | Configura gem5 en modo SE para ARMv8 + SVE: tipo de CPU, ancho, ROB, VL, jerarquía clásica o Ruby y número de núcleos. | 1 | Reconocimiento básico de la práctica de caché de gem5 y uso guiado del script de configuración. |
| 4. Preparación del entorno | Compila gem5 con la jerarquía y el protocolo requeridos y cross-compila binarios AArch64 estáticos. | 0 | Sin experiencia previa preparando Docker, toolchains cruzadas y dependencias de gem5. |
| 5. Ejecución de simulaciones | Ejecuta los barridos de E1–E5 y verifica que cada corrida termine con `stats.txt` válido. | 0 | Sin experiencia previa lanzando simulaciones en gem5 de forma autónoma. |
| 6. Programación de cargas de trabajo | Escribe y valida GEMM escalar y con SVE y delimita la región de interés con `m5_reset_stats()` y `m5_dump_stats()`. | 0 | Sin experiencia previa instrumentando kernels con operaciones de m5. |
| 7. Diseño experimental | Varía una variable a la vez y mantiene controladas las demás en los barridos. | 0 | Sin experiencia previa diseñando barridos paramétricos reproducibles en gem5. |
| 8. Recolección de resultados | Extrae de `stats.txt` las métricas de la ROI y las organiza en archivos CSV. | 0 | Desconocimiento inicial de la estructura de los bloques de estadísticas de gem5. |
| 9. Análisis de métricas | Interpreta IPC, CPI, speedup, eficiencia, fallos de caché e invalidaciones. | 0 | Sin experiencia previa aplicando estas métricas a resultados de simulación. |
| 10. Diagnóstico y resolución de problemas | Identifica y corrige errores de compilación, ejecución, instrumentación y estadísticas. | 0 | Sin experiencia previa depurando simuladores o errores propios de gem5 y Ruby. |
| 11. Reproducibilidad y gestión del trabajo | Mantiene repositorio Git, scripts y documentación para regenerar resultados. | 2 | Experiencia previa en organización de proyectos y uso básico de Git y scripts. |
| 12. Colaboración y comunicación técnica | Cumple acuerdos, documenta aportes e integra resultados y análisis del equipo. | 2 | Experiencia previa de trabajo modular, con necesidad de separar claramente aportes individuales y grupales. |

*(Escala: 0 = No lo ha hecho ni lo conoce; 1 = Lo conoce, pero necesita guía; 2 = Lo aplica con autonomía en casos conocidos; 3 = Lo aplica con dominio, resuelve imprevistos y puede enseñarlo).*

### 2. Brechas Prioritarias (Semana 1)

1. **Brecha 1: Preparar y validar el entorno gem5 ARM + SVE.**
   *Justificación:* Sin el entorno configurado no era posible ejecutar ninguna carga ni construir evidencia experimental.
   *Meta y fecha:* Antes del cierre de la Semana 1, identificar las herramientas necesarias, configurar el contenedor, compilar la biblioteca `libm5` y ejecutar un programa mínimo en modo SE.
   *Evidencia esperada:* Comandos registrados, `hola` ejecutado en ARM y archivos de salida válidos.

2. **Brecha 2: Implementar y validar GEMM escalar y con SVE.**
   *Justificación:* Las cargas instrumentadas eran necesarias para los experimentos E1, E3 y E6.
   *Meta y fecha:* Antes de iniciar los barridos, compilar GEMM con $N=64$ y $N=128$ para AArch64, delimitar la ROI y comprobar el resultado contra una solución conocida.
   *Evidencia esperada:* Código fuente, checksum correcto y bloques de estadísticas aislados.

3. **Brecha 3: Ejecutar simulaciones y diseñar barridos controlados.**
   *Justificación:* Era necesario convertir los parámetros microarquitectónicos en resultados comparables y reproducibles.
   *Meta y fecha:* En la Semana 2, completar E1 con diferentes modelos de CPU y exportar los resultados relevantes a CSV.
   *Evidencia esperada:* Script de ejecución, estadísticas válidas, tabla CSV y gráfica correspondiente.

---

## AC2: Ficha de Vigilancia Tecnológica

### 1. Tecnología Emergente 1: Biblioteca estándar de gem5 y gem5 Resources

- **¿Qué es la tecnología?** Es una colección de componentes reutilizables y materiales de ejecución que permite construir sistemas, cargar programas y organizar corridas con modelos probados.
- **¿Por qué importa en el contexto del proyecto?** Facilita configurar CPU, cachés y otros componentes sin duplicar infraestructura, además de permitir ejecutar múltiples variantes desde scripts reutilizables.
- **¿Cómo contribuye a mi aprendizaje?** Permite distinguir claramente la configuración efectiva del simulador, automatizar barridos y reproducir ejecuciones con parámetros explícitos.
- **Fuentes confiables:**
  1. Pai et al., "Toward Reproducible and Standardized Computer Architecture Simulation with gem5", ISPASS 2026: https://arch.cs.ucdavis.edu/simulation/2026/05/26/gem5-resources.html
  2. Documentación de gem5 MultiSim: https://www.gem5.org/documentation/general_docs/stdlib_api/gem5.utils.multisim.multisim.html

### 2. Tecnología Emergente 2: Arm Scalable Matrix Extension (SME)

- **¿Qué es la tecnología?** SME es una extensión de la arquitectura Arm orientada a operaciones matriciales, construida sobre capacidades vectoriales y diseñada para acelerar cómputo denso.
- **¿Por qué importa en el contexto del proyecto?** Representa una evolución natural de SVE para cargas tipo GEMM y permite comparar el desempeño de instrucciones escalares, vectoriales y matriciales.
- **¿Cómo contribuye a mi aprendizaje?** Ayuda a relacionar el nivel de paralelismo disponible con la expresión del kernel y con los costos de ancho, memoria y unidades funcionales.
- **Fuente confiable:** Arm, documentación de SME: https://developer.arm.com/documentation/ddi0616/latest

### 3. Tecnología Emergente 3: Agentes de IA para exploración del espacio de diseño

- **¿Qué es la tecnología?** Sistemas de asistencia capaces de revisar código, organizar barridos y automatizar análisis bajo restricciones de costo y ejecución.
- **¿Por qué importa en el contexto del proyecto?** Pueden apoyar la búsqueda de propuestas para E6 y la automatización de informes, pero sus resultados deben verificarse contra simulaciones y artefactos.
- **¿Cómo contribuye a mi aprendizaje?** Permite practicar la revisión crítica de recomendaciones automáticas y la separación entre sugerencias generadas y evidencia comprobada.
- **Fuente confiable:** Fu, Manley y Alian, "gem5 Co-Pilot: AI Assistant Agent for Architectural Design Space Exploration", 2025: https://arxiv.org/abs/2510.19577

### 4. Recursos de Aprendizaje Seleccionados

1. Tutorial de biblioteca estándar de gem5 (CS 433, Illinois): https://courses.grainger.illinois.edu/cs433/gem5/part1/cache_config
2. Notas de versión de gem5 sobre mejoras de la ISA Arm: https://gem5.googlesource.com/public/gem5/+show/refs/heads/master/RELEASE-NOTES.md
3. Versión del artículo de reproducibilidad en arXiv: https://arxiv.org/abs/2512.13479

---

## AC3: Bitácora de Aprendizaje Semanal

*(Se documentan las estrategias de aprendizaje utilizadas: [E1] consulta de documentación técnica, [E2] diagnóstico con archivos de salida y registros, [E3] pruebas incrementales y [E4] experimentación cuantitativa y análisis automatizado.)*

| Semana | Necesidad (Brecha asociada) | Estrategia y Acción realizada | Tiempo | Resultado obtenido | Evidencia verificable |
|---|---|---|---:|---|---|
| Semana 1 | Brecha 1: preparar el entorno ARM/gem5 | **[E1] Documentación técnica + [E3] Prueba incremental:** Revisé el enunciado y la documentación de gem5, configuré el flujo de compilación cruzada y probé los binarios auxiliares antes de avanzar a barridos completos. | Por completar | Quedó disponible un flujo ARM en modo SE y una configuración parametrizable para CPU, núcleos, ancho, ROB y VL. | [`configs/arm_se.py`](../../configs/arm_se.py), [`scripts/build.sh`](../../scripts/build.sh), [`results/hello/`](../../results/hello/) |
| Semana 2 | Brechas 2 y 3: aislar la ROI y comparar configuraciones | **[E2] Diagnóstico por logs + [E4] Análisis cuantitativo:** Revisé E1–E3, contrasté los CSV con `stats.txt` y probé configuraciones ante el problema de `TimeBuffer`; se fijó `wbWidth=8` en las ejecuciones válidas. La causa interna no quedó demostrada. | Por completar | Se obtuvieron tablas y análisis sobre CPU base, ancho/ROB y longitud vectorial, separando observaciones de hipótesis. | [`results/e1.csv`](../../results/e1.csv), [`results/e3.csv`](../../results/e3.csv), [`sections/e1.tex`](../sections/e1.tex), [`sections/e2.tex`](../sections/e2.tex), [`sections/e3.tex`](../sections/e3.tex) |
| Semana 3 | Brechas 2 y 3: comparar resultados vectoriales y paralelos | **[E4] Experimentación y verificación automatizada:** Revisé los resultados grupales de E4/E5 y trabajé en E6 con siete propuestas para $N=128$, verificando checksum y disponibilidad de estadísticas completas. | Por completar | `results/e6.csv` conserva las siete propuestas y sus métricas. E4/E5 se identifican como resultados grupales y no se atribuyen como ejecución individual. | [`results/e5/resumen/`](../../results/e5/resumen/), [`results/e6.csv`](../../results/e6.csv), [`scripts/run_e6.sh`](../../scripts/run_e6.sh), [`scripts/parse_e6.py`](../../scripts/parse_e6.py) |
| Semana 4 | Brecha 3: sintetizar el aprendizaje y el informe | **[E1] Síntesis documental + [E4] Contraste de resultados:** Integré E1–E3 y E6 con tablas y figuras y revisé el flujo LaTeX contra los artefactos del repositorio. | Por completar | El informe contiene las secciones experimentales y las figuras generadas; faltan registros fechados de horas y comprobaciones finales. | [`main.tex`](../main.tex), [`sections/e6.tex`](../sections/e6.tex), [`figures/`](../figures/) |

**Declaración de uso de IA.** Se utilizó Claude como apoyo en guía y borradores previos. Copilot ayudó a revisar código, automatizar análisis de E6 y organizar/redactar partes del informe y esta bitácora. E6 contó con asistencia y no se presenta como demostración independiente de autonomía. Los registros disponibles muestran checksum correcto y estadísticas completas.

[PENDIENTE: fechas reales, horas por semana y evidencias comprobadas personalmente.]

---

## AC4: Reflexión Crítica Individual

### 1. Contraste entre el Diagnóstico Inicial y el Estado Final (Semana 1 vs. Semana 4)

| Competencia | Nivel Inicial | Nivel Final | Cambio ($\Delta$) | Evidencia concreta que sustenta el nivel final alcanzado |
|---|:---:|:---:|:---:|---|
| 1. Comprensión del problema y modelo de costo | 1 | 2 | **+1** | Relacioné el presupuesto y los trade-offs de E6 en [`e6.tex`](../sections/e6.tex). |
| 2. Fundamentos de arquitectura | 1 | 2 | **+1** | Analicé ancho, ROB, SVE y memoria en E1–E3. |
| 3. Configuración de gem5 | 1 | 2 | **+1** | Utilicé CPU, núcleos y VL en [`arm_se.py`](../../configs/arm_se.py). |
| 4. Preparación del entorno | 0 | 2 | **+2** | Revisé la compilación cruzada y usé los artefactos definidos en [`build.sh`](../../scripts/build.sh); gem5 ya estaba disponible en el entorno compartido. |
| 5. Ejecución de simulaciones | 0 | 2 | **+2** | Trabajé con resultados de E1, E3 y E6; E6 contó con asistencia y E4/E5 son resultados grupales. |
| 6. Programación de cargas de trabajo | 0 | 1 | **+1** | Los kernels y su compilación están disponibles, pero no tengo evidencia suficiente para acreditar autonomía en su autoría. |
| 7. Diseño experimental | 0 | 2 | **+2** | Participé en el análisis de barridos E1–E3 y siete propuestas de E6. |
| 8. Recolección de resultados | 0 | 2 | **+2** | Utilicé [`parse_stats.py`](../../scripts/parse_stats.py), [`parse_e6.py`](../../scripts/parse_e6.py) y CSV generados. |
| 9. Análisis de métricas | 0 | 2 | **+2** | Analicé ciclos/MAC, speedup y rendimiento/costo en el informe. |
| 10. Diagnóstico y resolución de problemas | 0 | 2 | **+2** | Revisé registros de `TimeBuffer` y errores de integración LaTeX; la causa interna de `TimeBuffer` no quedó demostrada. |
| 11. Reproducibilidad y gestión del trabajo | 2 | 2 | **0** | Los scripts, CSV y figuras permiten reproducir partes del proyecto, aunque no existe un comando único para todo el flujo. |
| 12. Colaboración y comunicación técnica | 2 | 2 | **0** | Contribuí a la integración modular del informe y distinguí aportes individuales y grupales. |

### 2. Evaluación Crítica de la Eficacia de las Estrategias de Aprendizaje

1. **Estrategia que NO funcionó al inicio — Ejecutar comandos antiguos sin comprobar la versión:**
   Algunos parámetros dejaban de ser válidos o producían comportamientos distintos tras cambios en gem5. Esto mostró que era necesario comprobar la documentación y la versión efectiva antes de repetir una instrucción.

2. **Estrategia altamente eficaz 1 — Validación incremental con casos pequeños:**
   Probar primero un programa mínimo, verificar el checksum y confirmar el bloque de estadísticas permitió detectar problemas antes de iniciar barridos costosos.

3. **Estrategia altamente eficaz 2 — Inspección cruzada de CSV, `stats.txt` y registros:**
   Contrastar un valor del resumen con su configuración y estadísticas ayudó a localizar mediciones contaminadas o incompatibilidades de extracción.

4. **Estrategia altamente eficaz 3 — Verificación crítica del trabajo asistido por IA:**
   La asistencia aceleró diagnóstico y redacción, pero el aprendizaje dependió de revisar los comandos, ejecutar las pruebas y comprobar los artefactos. En E6 esta restricción limita la evidencia de autonomía individual.

### 3. Plan de Mejora Transferible ante una Próxima Tecnología Nueva

Si debo trabajar con otro simulador o herramienta de medición de rendimiento, aplicaré tres cambios desde el inicio:

1. **Validar un caso mínimo con la configuración real.** Prepararé una carga pequeña con resultado conocido y conservaré versión, comando, configuración efectiva y salida antes de ejecutar un barrido.
2. **Definir las métricas y su alcance antes de extraerlas.** Registraré unidad, archivo de origen y relación con la ROI para evitar mezclar estadísticas de inicialización y medición.
3. **Documentar y reproducir desde el inicio.** Anotaré fecha, tiempo, comando, resultado y responsable; separaré trabajo individual y grupal y reservaré tiempo para verificar personalmente los resultados asistidos y preparar la exposición.
