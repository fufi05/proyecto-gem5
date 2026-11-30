# Aprendizaje Continuo — Proyecto gem5 GEMM

**Estudiante:** Jorge Pérez  
**Rol técnico en el equipo:** Responsable del Experimento 5 (Coherencia de caché y falso compartido con MESI y MOESI)

---

## AC1: Diagnóstico de Competencias y Brechas Prioritarias

### 1. Matriz de Autoevaluación Inicial (Semana 1)

| Competencia | Desempeño observable | Nivel Inicial (0–3) | Justificación / Evidencia Inicial |
|---|---|:---:|---|
| 1. Comprensión del problema y modelo de costo | Identifica el objetivo del proyecto, el límite de costo y el aporte de E5 a la selección de configuraciones. | 1 | Podía ubicar E5 dentro del proyecto, pero necesitaba relacionar sus mediciones con las decisiones de diseño del equipo. |
| 2. Fundamentos de arquitectura | Explica la coherencia entre cachés privadas y el falso compartido en una línea de caché. | 1 | Conocía la jerarquía de memoria y el concepto de línea de caché. Me faltaba interpretar los traspasos de permisos en una ejecución multinúcleo. |
| 3. Configuración de gem5 | Identifica y verifica el modo SE para ARM, el modelo de CPU, Ruby, el protocolo y el número de núcleos. | 0 | Al inicio necesitaba guía para localizar los ejecutables y distinguir una configuración con cachés clásicas de otra con Ruby. |
| 4. Preparación del entorno | Prepara las rutas y dependencias para ejecutar un binario AArch64 en el simulador. | 0 | Necesitaba identificar qué artefactos del entorno compartido requería E5 y cómo configurar las rutas en mi equipo. |
| 5. Ejecución de simulaciones | Ejecuta casos piloto y corridas definitivas y comprueba la terminación y los archivos de salida. | 0 | Mi primer paso fue averiguar cómo lanzar una simulación del E5 y dónde quedaban sus resultados. |
| 6. Programación de cargas de trabajo | Implementa un microbenchmark multihilo y valida el conteo final de cada hilo en ambas variantes. | 1 | Tenía experiencia en C y validación de programas. Necesitaba aplicarla a la distribución de contadores por línea y a la instrumentación de gem5. |
| 7. Diseño experimental | Define comparaciones controladas por protocolo, número de núcleos y distribución de datos. | 1 | Podía plantear una comparación entre dos variantes, pero necesitaba organizar las combinaciones completas de E5. |
| 8. Recolección de resultados | Selecciona el bloque de estadísticas de la región de interés y documenta las métricas en un CSV. | 0 | Necesitaba aprender a identificar los volcados de estadísticas y los contadores de Ruby. |
| 9. Análisis de métricas | Interpreta invalidaciones, traspasos, pasos de mensajes, latencia media de fallo y tiempo simulado. | 1 | Conocía qué representa un fallo de caché, pero me faltaba relacionar los contadores del simulador con el rendimiento de la carga. |
| 10. Diagnóstico y resolución de problemas | Usa la salida de consola, la configuración y los archivos de resultados para identificar problemas de ejecución o medición. | 1 | Tenía experiencia revisando resultados de pruebas en C. Necesitaba entender los mensajes y las salidas propias de gem5. |
| 11. Reproducibilidad y gestión del trabajo | Organiza código, comandos, evidencia y scripts de procesamiento en Git. | 2 | Ya utilizaba repositorios y scripts de verificación en trabajos anteriores de arquitectura. |
| 12. Colaboración y comunicación técnica | Coordina dependencias con el equipo y comunica el procedimiento y los resultados del E5. | 1 | Tenía una tarea individual definida. Necesitaba acordar cómo usar el entorno compartido y cómo incorporar el GEMM paralelo de E4. |

*(Escala: 0 = No lo ha hecho ni lo conoce; 1 = Lo conoce, pero necesita guía; 2 = Lo aplica con autonomía en casos conocidos; 3 = Lo aplica con dominio, resuelve imprevistos y puede enseñarlo).*

### 2. Brechas Prioritarias (Semana 1)

1. **Brecha 1: Preparar y validar el flujo de ejecución de gem5 para ARM con Ruby.**  
   *Justificación:* Partía de nivel 0 en configuración, preparación del entorno y ejecución. El E5 requiere verificar que el ejecutable de gem5 admita ARM y el protocolo de coherencia correspondiente.  
   *Meta y fecha:* Antes de las corridas definitivas, identificar los binarios y las rutas necesarias, comprobar una ejecución en modo SE y validar un piloto del microbenchmark con 2 núcleos en Ruby.  
   *Evidencia esperada:* Comando utilizado, registro de simulación, `config.ini` y `stats.txt` del piloto.

2. **Brecha 2: Implementar y validar el microbenchmark de falso compartido.**  
   *Justificación:* Necesitaba aislar el efecto de la distribución de los datos. En `nopad`, los contadores debían compartir una línea de caché. En `pad`, cada contador debía ocupar su propia línea de 64 bytes.  
   *Meta y fecha:* Antes de lanzar el barrido, implementar `false_sharing.c` y comprobar localmente las dos variantes con 2, 4 y 8 hilos y 100 000 incrementos por hilo.  
   *Evidencia esperada:* Código de `src/false_sharing.c`, conteos finales por hilo y matriz de las 12 combinaciones con MESI y MOESI.

3. **Brecha 3: Extraer e interpretar métricas de coherencia y documentar resultados reproducibles.**  
   *Justificación:* Los pasos de mensajes, las invalidaciones explícitas y los traspasos describen eventos distintos. También necesitaba delimitar la región de interés (ROI) y entender qué operaciones forman la media de latencia.  
   *Meta y fecha:* Para la entrega del informe, organizar los resultados del microbenchmark y del GEMM paralelo, incorporar el ejecutable de E4 a la matriz correspondiente e interpretar las métricas junto con el tiempo simulado.  
   *Evidencia esperada:* `stats.txt` y registros de ejecución, CSV de resultados, gráfica comparativa y sección E5 del informe.

---

## AC2: Ficha de Vigilancia Tecnológica

### 1. Tecnología Emergente 1: Arm AMBA CHI en gem5 Ruby

- **¿Qué es la tecnología?** CHI es una especificación de interconexión coherente de Arm. Su modelo en Ruby permite configurar los controladores y estudiar opciones como las transferencias directas de datos entre cachés.
- **¿Por qué importa en el contexto del proyecto?** E5 midió dos implementaciones de coherencia de Ruby. Con CHI podría plantear un experimento posterior que mantenga la misma carga y varíe una opción de transferencia dentro de un modelo configurable. En E5 medí MESI y MOESI.
- **¿Cómo contribuye a mi aprendizaje?** Me ayuda a distinguir el protocolo de coherencia, la organización de la jerarquía y el camino que siguen los datos. Esa distinción resulta importante para explicar por qué dos configuraciones pueden producir cantidades distintas de pasos de mensajes.
- **Fuentes confiables:**
  1. gem5, [CHI](https://www.gem5.org/documentation/general_docs/ruby/CHI/).
  2. gem5, [Introducción a Ruby y protocolos de coherencia compatibles](https://www.gem5.org/documentation/general_docs/ruby/).

### 2. Tecnología Emergente 2: Análisis de falso compartido con `perf c2c` en Linux

- **¿Qué es la tecnología?** Es una herramienta de análisis de accesos entre cachés que puede localizar líneas con contención e identificar los desplazamientos dentro de esas líneas. Su disponibilidad depende de las capacidades de muestreo de la plataforma.
- **¿Por qué importa en el contexto del proyecto?** En gem5 pude controlar el protocolo y comparar `pad` y `nopad`. En un equipo compatible, `perf c2c` serviría para buscar el mismo patrón de accesos a contadores independientes dentro de una línea durante una ejecución nativa.
- **¿Cómo contribuye a mi aprendizaje?** Me da un procedimiento para trasladar el diagnóstico a otro programa. Primero localizaría la línea con contención, después identificaría los campos que usan los hilos y finalmente mediría el efecto de cambiar su distribución.
- **Fuentes confiables:**
  1. Linux Kernel Documentation, [False Sharing](https://www.kernel.org/doc/html/latest/kernel-hacking/false-sharing.html).
  2. Linux Kernel, [Manual de `perf c2c` incluido con el código fuente](https://kernel.googlesource.com/pub/scm/linux/kernel/git/stable/linux/+/473f6c8f437b049f8ec015d57cd59bb983b1d85c/tools/perf/Documentation/perf-c2c.txt).

### 3. Recursos de Aprendizaje Seleccionados

1. **Recurso práctico.** *Learning gem5* explica cómo usar `config.ini` para verificar la configuración efectiva y cómo interpretar los bloques de `stats.txt`. [Understanding gem5 statistics and output](https://www.gem5.org/documentation/learning_gem5/part1/gem5_stats/).
2. **Recurso teórico.** Las fichas de Ruby describen los estados y las transiciones de los controladores. Las usé como referencia para interpretar las solicitudes exclusivas reenviadas y los eventos explícitos de invalidación. [MESI Two Level](https://www.gem5.org/documentation/general_docs/ruby/MESI_Two_Level/) · [MOESI CMP Directory](https://www.gem5.org/documentation/general_docs/ruby/MOESI_CMP_directory/).

---

## AC3: Bitácora de Aprendizaje Semanal

*(Estrategias de aprendizaje: **[E1] Consulta de documentación técnica**, **[E2] Diagnóstico mediante consola y archivos de salida**, **[E3] Desarrollo y validación con pruebas locales** y **[E4] Experimentación controlada y análisis cuantitativo**. Las semanas agrupan el trabajo por etapa. Los tiempos quedan por completar con el registro personal.)*

| Semana | Necesidad (Brecha asociada) | Estrategia y Acción realizada | Tiempo | Resultado obtenido | Evidencia verificable |
|---|---|---|---:|---|---|
| Semana 1 | Brecha 1. Identificar los requisitos del entorno | **[E1] Documentación técnica.** Revisé qué necesitaba una corrida de ARM en modo SE con Ruby y cómo resolver las rutas de gem5 y del programa. | Por completar | Identifiqué los componentes que debía validar para utilizar MESI y MOESI en el E5. | [Configuración del proyecto](https://github.com/fufi05/proyecto-gem5/tree/main/configs). |
| Semana 1 | Brecha 2. Avanzar con la carga de prueba | **[E3] Prueba local.** Implementé las variantes `nopad` y `pad` y comprobé los conteos con 2, 4 y 8 hilos. | Por completar | Los casos nativos alcanzaron los 100 000 incrementos esperados por hilo. Pude validar el microbenchmark mientras el equipo coordinaba el entorno. | [Código de `false_sharing.c`](https://github.com/fufi05/proyecto-gem5/blob/main/src/false_sharing.c). |
| Semana 2 | Brechas 1 y 2. Validar el piloto | **[E2] Diagnóstico con archivos de salida.** Revisé las primeras ejecuciones de `pad` y `nopad` con MESI y 2 núcleos. Contrasté el registro con `stats.txt` para identificar el volcado de la ROI. | Por completar | Obtuve dos casos comparables y pude usar la configuración, el registro y las estadísticas como evidencia de la corrida. | [Evidencia de simulación del E5](https://github.com/fufi05/proyecto-gem5/tree/56b54046f340ad03516bbb8b5f56145ba935340f/results/e5). |
| Semana 2 | Brecha 3. Organizar la recolección de resultados | **[E2] Inspección de la ROI + [E3] Automatización.** Organicé la matriz de corridas y el registro de métricas. Documenté cómo volver a generar el resumen desde las estadísticas publicadas. | Por completar | Quedó un procedimiento reproducible para extraer las métricas del primer bloque del microbenchmark y revisar las 12 combinaciones. | [Scripts y matriz de corridas](https://github.com/fufi05/proyecto-gem5/tree/main/scripts) · [README](https://github.com/fufi05/proyecto-gem5#readme). |
| Semana 3 | Brechas 2 y 3. Medir el efecto de la distribución de contadores | **[E4] Comparación controlada.** Comparé ambas variantes para cada combinación de protocolo y número de núcleos, con el mismo trabajo por hilo. | Por completar | A 8 núcleos, el relleno redujo el tiempo simulado de 8,806 a 1,008 ms en MESI y de 8,157 a 1,008 ms en MOESI. | [Análisis del microbenchmark](https://chatgpt.com/library?file_id=libfile_56d2749a9d6c8191993b186c626c55b6&account_id=personal). |
| Semana 3 | Brecha 3. Explicar contadores que cambian en direcciones distintas | **[E1] Consulta de transiciones + [E4] Análisis de fallos.** Comparé los eventos explícitos `Inv` con los traspasos `Fwd_GETX`. Revisé cuántos fallos y qué tipos de acceso contribuían a la latencia media. | Por completar | En MESI con 2 núcleos, el relleno elevó la latencia media de 25,06 a 91,16 ciclos y redujo los fallos de 199 032 a 189. Esto explicó por qué el tiempo simulado bajó mientras aumentó la media. | [Análisis de métricas y latencia](https://chatgpt.com/library?file_id=libfile_56d2749a9d6c8191993b186c626c55b6&account_id=personal). |
| Semana 4 | Brecha 3. Incorporar GEMM paralelo y comunicar los resultados | **[E4] Comparación con otra carga.** Incorporé las mediciones de GEMM paralelo para matrices de tamaño 64 y 128 a la sección y al guion del E5. | Por completar | La diferencia relativa de tiempo entre protocolos fue menor al 1,1 % en las seis comparaciones de GEMM, usando MESI como referencia. El informe reunió 12 corridas del microbenchmark y 12 de GEMM. | [Informe en LaTeX](https://chatgpt.com/library?file_id=libfile_97b27c6ce4d481918037ecbcaf645769&account_id=personal) · [Guion de presentación](https://chatgpt.com/library?file_id=libfile_c3212e2998688191b59a4402bd13a03c&account_id=personal). |

---

## AC4: Reflexión Crítica Individual

### 1. Contraste entre el Diagnóstico Inicial y el Estado Final (Semana 1 vs. Semana 4)

| Competencia | Nivel Inicial | Nivel Final | Cambio ($\Delta$) | Evidencia concreta que sustenta el nivel final alcanzado |
|---|:---:|:---:|:---:|---|
| 1. Comprensión del problema y modelo de costo | 1 | 2 | **+1** | Relacioné el resultado del E5 con una decisión de diseño del proyecto. La disposición de contadores afectó el rendimiento a igual número de núcleos y bajo el mismo protocolo. |
| 2. Fundamentos de arquitectura | 1 | 3 | **+2** | Expliqué por qué escrituras a contadores distintos pueden competir por permisos sobre la misma línea y distinguí los eventos explícitos `Inv` de los traspasos `Fwd_GETX`. |
| 3. Configuración de gem5 | 0 | 2 | **+2** | Trabajé con configuraciones ARM en modo SE, Ruby, `ArmTimingSimpleCPU`, líneas de 64 bytes y 2, 4 y 8 núcleos. |
| 4. Preparación del entorno | 0 | 2 | **+2** | Documenté los requisitos del ejecutable ARM, las rutas de gem5 y las opciones para usar un binario de gem5 por protocolo o un binario que incluya ambos. |
| 5. Ejecución de simulaciones | 0 | 2 | **+2** | Pasé de revisar dos casos piloto a trabajar con el barrido completo y su evidencia de ejecución para 24 combinaciones. |
| 6. Programación de cargas de trabajo | 1 | 3 | **+2** | Implementé y validé dos distribuciones de contadores en `false_sharing.c`. Delimité la ROI y comprobé el trabajo realizado por cada hilo. |
| 7. Diseño experimental | 1 | 3 | **+2** | Organicé las 12 combinaciones de falso compartido y las 12 de GEMM. Para comparar `pad` y `nopad`, mantuve fijos el protocolo, el número de núcleos y los incrementos por hilo. |
| 8. Recolección de resultados | 0 | 3 | **+3** | Organicé la extracción reproducible desde el primer bloque de `stats.txt` del microbenchmark y documenté el alcance y la unidad de las métricas. |
| 9. Análisis de métricas | 1 | 3 | **+2** | Expliqué por qué la latencia media puede subir al reducirse la cantidad de fallos y mostré que, en GEMM con $N=128$ y 8 núcleos, una razón de 2,57× en pasos de mensajes coexistió con una diferencia de tiempo de 0,92 %. |
| 10. Diagnóstico y resolución de problemas | 1 | 2 | **+1** | Usé el registro, `config.ini` y `stats.txt` para revisar la configuración, reconocer la terminación y seleccionar las estadísticas de la ROI. |
| 11. Reproducibilidad y gestión del trabajo | 2 | 3 | **+1** | Documenté en el README cómo lanzar el barrido y regenerar los resultados del microbenchmark con `scripts/reproducir_e5.py`. |
| 12. Colaboración y comunicación técnica | 1 | 2 | **+1** | Coordiné la incorporación del GEMM de E4 al E5 y preparé el procedimiento, el análisis escrito y el guion de exposición de mi experimento. |

### 2. Evaluación Crítica de la Eficacia de las Estrategias de Aprendizaje

1. **Estrategia que NO funcionó al inicio — Tomar `Inv` como indicador principal del falso compartido.**  
   Al comparar los primeros casos, el cambio en `Inv` parecía pequeño frente al cambio de tiempo. Revisar las transiciones de Ruby aclaró la diferencia. A 8 núcleos con MESI, los eventos `Inv` pasaron de 76 a 57 con el relleno y los traspasos desde `M` por `Fwd_GETX` bajaron de 800 022 a 50. Esta lectura me enseñó a comprobar qué evento contabiliza cada métrica antes de usarla para sustentar una conclusión.

2. **Estrategia altamente eficaz 1 — Validación del microbenchmark en el equipo local.**  
   Probar los conteos con 2, 4 y 8 hilos permitió verificar la carga mientras se coordinaba gem5. Para la fase de simulación ya tenía un resultado funcional esperado en cada variante. Eso facilitó identificar si un problema correspondía a la carga o a la configuración y ejecución del simulador.

3. **Estrategia altamente eficaz 2 — Validación del piloto con configuración, registro y estadísticas.**  
   Revisar los tres archivos me permitió confirmar qué configuración corrió, cómo terminó la ejecución y dónde quedaron las mediciones de la ROI. Automatizar a partir de ese piloto hizo más fácil repetir la extracción y rastrear un dato del resumen hasta su corrida.

4. **Estrategia altamente eficaz 3 — Comparación de varias métricas y dos cargas de trabajo.**  
   En el microbenchmark, separar los contadores redujo considerablemente el tiempo. En GEMM, hubo diferencias visibles en los pasos de mensajes y las diferencias de tiempo entre protocolos se mantuvieron por debajo del 1,1 %. Cada combinación se ejecutó una vez. Esta experiencia me enseñó a formular conclusiones para la carga medida y a reservar la evaluación de variabilidad para un diseño con repeticiones.

### 3. Plan de Mejora Transferible ante una Próxima Tecnología Nueva

Si debo trabajar con otro simulador o una herramienta de medición de rendimiento, aplicaré tres cambios desde el inicio:

1. **Validar un caso mínimo con la configuración real.** Prepararé una carga pequeña con un resultado conocido y conservaré la versión de la herramienta, el comando, la configuración efectiva y el registro de salida antes de ejecutar un barrido.
2. **Definir las métricas y su alcance antes de extraerlas.** Para cada contador anotaré el evento, la unidad, el archivo de origen y su relación con la ROI. Al comparar distintos números de hilos, incluiré una medida normalizada por unidad de trabajo cuando cambie el volumen total.
3. **Planificar repeticiones e integración desde la matriz de corridas.** Separaré los casos piloto de los definitivos y acordaré temprano los argumentos y la validación de las cargas que aporte otro integrante. Incorporaré repeticiones para poder informar la dispersión junto con las diferencias observadas.

