# Aprendizaje continuo en gem5

**Jorge Pérez · Experimento 5 (E5)**  
Coherencia de caché y falso compartido con MESI y MOESI

## AC1 · Diagnóstico y plan de aprendizaje

### Autoevaluación inicial

| Competencia | Nivel | Justificación inicial |
|---|:---:|---|
| 1. Problema y modelo de costo | 1 | Entendía el objetivo de E5. Necesitaba relacionarlo con las decisiones de diseño del equipo. |
| 2. Fundamentos de arquitectura | 1 | Conocía las líneas de caché. Necesitaba entender los traspasos de permisos entre núcleos. |
| 3. Configuración de gem5 | 0 | Todavía no había configurado una simulación ARM en modo SE con Ruby. |
| 4. Preparación del entorno | 0 | No había preparado las rutas de gem5 ni verificado los binarios AArch64 del proyecto. |
| 5. Ejecución de simulaciones | 0 | Desconocía cómo lanzar un caso de E5 y comprobar su terminación. |
| 6. Programación de cargas | 1 | Tenía experiencia en C. Me faltaba aplicar la alineación de contadores y delimitar la región de interés (ROI). |
| 7. Diseño experimental | 1 | Podía comparar dos variantes. Necesitaba organizar la matriz por protocolo, núcleos y distribución de datos. |
| 8. Recolección de resultados | 0 | Aún no sabía identificar el bloque de la ROI en `stats.txt` ni seleccionar los contadores de Ruby. |
| 9. Análisis de métricas | 1 | Sabía qué era un fallo de caché. Me faltaba relacionar los contadores de coherencia con el tiempo. |
| 10. Diagnóstico de problemas | 1 | Tenía experiencia con pruebas en C. Necesitaba interpretar los registros y las salidas de gem5. |
| 11. Reproducibilidad y gestión | 2 | Ya utilizaba Git y scripts de verificación en proyectos de arquitectura. |
| 12. Colaboración y comunicación | 1 | Tenía claro mi rol. Me faltaba coordinar el entorno compartido y la integración de GEMM de E4. |

**Escala.** 0 = sin práctica ni dominio operativo · 1 = requiere guía · 2 = actúa con autonomía en casos conocidos · 3 = domina la tarea, resuelve imprevistos y puede explicarla.

### Tres brechas prioritarias

1. **Validar la ejecución en gem5 ARM con Ruby.** Meta al **26/11/2026**. Verificar rutas y binarios y terminar un piloto con MESI y 2 núcleos. Evidencia esperada: comando, registro, `config.ini` y `stats.txt`.
2. **Implementar y probar el microbenchmark.** Meta al **22/11/2026**. Probar `pad` y `nopad` con 2, 4 y 8 hilos y comprobar 100 000 incrementos por hilo. Evidencia esperada: `false_sharing.c` y conteos finales.
3. **Extraer y explicar las métricas de E5.** Meta al **29/11/2026**. Organizar 12 casos del microbenchmark y 12 de GEMM, y relacionar el tráfico de coherencia y la latencia media con el tiempo simulado. Evidencia esperada: estadísticas, CSV, gráficas y sección E5.

*Las fechas meta son referenciales y se reconstruyeron a partir de los avances disponibles de noviembre de 2026.*

## AC2 · Vigilancia tecnológica

### Arm AMBA CHI en gem5 Ruby

**Qué es.** Una especificación de interconexión coherente de Arm. El modelo de Ruby permite configurar controladores y estudiar opciones como las transferencias directas entre cachés.

**Relación con E5 y aporte a mi aprendizaje.** Con la misma carga del microbenchmark podría variar una opción de transferencia y medir cómo cambia el tráfico. Esto me permitiría distinguir las reglas de coherencia de la ruta que siguen los datos, dos factores que importan al interpretar los pasos de mensajes de MESI y MOESI.

[Ficha oficial de CHI en gem5](https://www.gem5.org/documentation/general_docs/ruby/CHI/) · [Documentación de Ruby](https://www.gem5.org/documentation/general_docs/ruby/)

### Compute Express Link 4.0 y CXL.cache

**Qué es.** CXL conecta un anfitrión con dispositivos como aceleradores. Con CXL.cache, un dispositivo compatible puede acceder de forma coherente a memoria del anfitrión y almacenar copias en su caché.

**Relación con E5 y aporte a mi aprendizaje.** E5 estudió la coherencia entre núcleos. CXL amplía la pregunta a un sistema con CPU y acelerador. En un estudio futuro, identificaría quién mantiene una copia, qué componente tramita los permisos y qué contadores permiten seguir el tráfico para separar el efecto de la coherencia del costo de la interconexión. Esta ficha es una ampliación documental de la versión corregida.

[CXL Consortium, especificación 4.0, capítulo 2](https://computeexpresslink.org/wp-content/uploads/2026/02/CXL-Specification_rev4p0_ver1p0_2026February26_clean_evalcopy_v2.pdf) · [Linux Kernel, protocolos CXL](https://www.kernel.org/doc/html/latest/driver-api/cxl/devices/device-types.html)

### Recursos de aprendizaje

- **Learning gem5.** Guía práctica para comprobar la configuración efectiva en `config.ini` e identificar los bloques de `stats.txt`. [Estadísticas y archivos de salida](https://www.gem5.org/documentation/learning_gem5/part1/gem5_stats/)
- **Protocolos de Ruby.** Las fichas de los controladores permiten relacionar las solicitudes reenviadas con los eventos explícitos de invalidación. [MESI Two Level](https://www.gem5.org/documentation/general_docs/ruby/MESI_Two_Level/) · [MOESI CMP Directory](https://www.gem5.org/documentation/general_docs/ruby/MOESI_CMP_directory/)
- **Linux `perf c2c`.** Recurso práctico para localizar líneas con contención y revisar los desplazamientos dentro de cada línea en un equipo compatible. Permite plantear una validación nativa del patrón observado en gem5. [Guía de falso compartido de Linux](https://www.kernel.org/doc/html/latest/kernel-hacking/false-sharing.html)

## AC3 · Bitácora de aprendizaje

**Estrategias.** S1 = documentación técnica · S2 = diagnóstico con registros · S3 = desarrollo y pruebas · S4 = comparación controlada y análisis cuantitativo.

*Las semanas y fechas de noviembre de 2026 son aproximadas. La columna de tiempo estima la dedicación personal a cada actividad.*

| Semana y fecha aprox. | Necesidad | Estrategia y acción | Tiempo estimado | Resultado | Evidencia |
|---|---|---|:---:|---|---|
| 1 · 05–08 nov. | B1. Identificar requisitos del entorno. | **S1.** Revisé los requisitos de ARM en modo SE con Ruby y las rutas necesarias. | 1 h | Identifiqué los componentes que debía comprobar para usar MESI y MOESI. | [Configs ARM](https://github.com/fufi05/proyecto-gem5/tree/main/configs) |
| 2 · 12–18 nov. | B2. Diseñar una carga aislada. | **S1 y S3.** Planifiqué contadores juntos o separados por líneas de 64 bytes y definí cómo validar los conteos. | 1 h | Definí qué debía cambiar entre variantes y qué trabajo debía mantenerse constante. | [Diseño reflejado en el código](https://github.com/fufi05/proyecto-gem5/blob/main/src/false_sharing.c) |
| 3 · 20–22 nov. | B2. Comprobar la carga. | **S3.** Implementé `pad` y `nopad` y comprobé los conteos con 2, 4 y 8 hilos. | 2 h | Las pruebas nativas alcanzaron 100 000 incrementos por hilo en las dos variantes. | [Código fuente](https://github.com/fufi05/proyecto-gem5/blob/main/src/false_sharing.c) |
| 4 · 26 nov. | B1 y B2. Validar el piloto. | **S2.** Revisé `config.ini`, el registro y el volcado de la ROI en dos casos MESI de 2 núcleos. | 1 h 30 min | Confirmé que ambos casos eran comparables y ubiqué sus estadísticas. | [Archivos de simulación](https://github.com/fufi05/proyecto-gem5/tree/56b54046f340ad03516bbb8b5f56145ba935340f/results/e5) |
| 4 · 26–27 nov. | B3. Repetir la extracción. | **S2 y S3.** Organicé el barrido y automaticé la extracción del primer bloque del microbenchmark. | 2 h | Quedó un procedimiento para regenerar el resumen de las 12 combinaciones. | [Scripts](https://github.com/fufi05/proyecto-gem5/tree/main/scripts) · [README](https://github.com/fufi05/proyecto-gem5#readme) |
| 4 · 27–28 nov. | B3. Explicar tráfico, tiempo y latencia. | **S1 y S4.** Contrasté `Inv` con `Fwd_GETX` y revisé cantidad y latencia de fallos. | 2 h 30 min | En MESI con 2 núcleos y relleno, los fallos bajaron de 199 032 a 189 y la media subió de 25,06 a 91,16 ciclos. En 8 núcleos, el relleno redujo el tiempo de 8,806 a 1,008 ms. | [Análisis E5](https://chatgpt.com/library?file_id=libfile_56d2749a9d6c8191993b186c626c55b6&account_id=personal) |
| 4 · 29 nov. | B3. Comparar con GEMM y comunicar. | **S4.** Incorporé GEMM con N = 64 y 128 al informe y al guion. | 2 h | La diferencia de tiempo entre protocolos fue menor al 1,1 % en las seis comparaciones, con MESI como referencia. | [Sección E5](https://chatgpt.com/library?file_id=libfile_ed70e5ff74448191bbb71ec8e73d4ab9&account_id=personal) · [Guion](https://chatgpt.com/library?file_id=libfile_c3212e2998688191b59a4402bd13a03c&account_id=personal) |

**Uso de IA generativa.** Utilicé apoyo de IA para revisar la redacción, organizar la bitácora y ampliar la ficha de vigilancia. Los resultados cuantitativos se fundamentan en las corridas de gem5 y el análisis de E5 enlazados en la tabla.

## AC4 · Reflexión crítica individual

### Comparación de la autoevaluación inicial y final

| Competencia | Inicial → final | Cambio | Evidencia del nivel final |
|---|:---:|:---:|---|
| 1. Problema y modelo de costo | 1 → 2 | +1 | Relacioné el resultado de E5 con elegir la disposición de los contadores a igual configuración. |
| 2. Fundamentos de arquitectura | 1 → 3 | +2 | Expliqué la competencia por permisos y distinguí `Inv` de `Fwd_GETX`. |
| 3. Configuración de gem5 | 0 → 2 | +2 | Revisé ARM SE, Ruby, `ArmTimingSimpleCPU` y las configuraciones de 2, 4 y 8 núcleos. |
| 4. Preparación del entorno | 0 → 2 | +2 | Documenté rutas y opciones de binarios gem5 por protocolo. |
| 5. Ejecución de simulaciones | 0 → 2 | +2 | Pasé de revisar dos casos piloto al barrido de 24 combinaciones. |
| 6. Programación de cargas | 1 → 3 | +2 | Implementé y validé dos variantes y delimité la ROI. |
| 7. Diseño experimental | 1 → 3 | +2 | Organicé 12 casos de falso compartido y 12 de GEMM con variables controladas. |
| 8. Recolección de resultados | 0 → 3 | +3 | Automaticé la extracción reproducible y documenté el alcance y las unidades. |
| 9. Análisis de métricas | 1 → 3 | +2 | Expliqué por qué subió la latencia media cuando bajó la cantidad de fallos. |
| 10. Diagnóstico de problemas | 1 → 2 | +1 | Contrasté la configuración efectiva, el registro y las estadísticas del piloto. |
| 11. Reproducibilidad y gestión | 2 → 3 | +1 | Documenté en el README cómo ejecutar el barrido y regenerar su resumen. |
| 12. Colaboración y comunicación | 1 → 2 | +1 | Integré el GEMM de E4 y preparé la sección técnica y el guion de E5. |

### Eficacia de las estrategias

- **S1 · Documentación técnica.** Fue eficaz para distinguir el significado de los eventos. Usar `Inv` como indicador principal resultó insuficiente. En MESI con 8 núcleos, el relleno redujo los eventos `Inv` de 76 a 57 y los traspasos desde M por `Fwd_GETX` de 800 022 a 50. La revisión de las transiciones aclaró la diferencia (AC3, 27–28 nov.).
- **S2 · Diagnóstico con registros.** Fue eficaz porque el piloto permitió confirmar la configuración y ubicar la ROI antes de automatizar la extracción (AC3, 26–27 nov.).
- **S3 · Desarrollo y pruebas.** Fue eficaz porque validar los conteos con 2, 4 y 8 hilos me dio una referencia funcional antes de correr en gem5 (AC3, 20–22 nov.).
- **S4 · Comparación controlada.** Fue eficaz para acotar la conclusión a la carga medida. En GEMM, con N = 128 y 8 núcleos, una razón de 2,57× en pasos de mensajes coexistió con una diferencia de 0,92 % en tiempo. Cada combinación se ejecutó una vez, así que la variabilidad quedó sin medir (AC3, 29 nov.).

### Qué cambiaría ante otra tecnología

Empezaría con un caso mínimo y guardaría el comando y la configuración efectiva. Definiría desde el piloto qué cuenta cada métrica, su unidad, el bloque de la ROI y cuándo normalizar por trabajo. Acordaría temprano la integración de las cargas de otros integrantes e incluiría repeticiones para informar la dispersión.
