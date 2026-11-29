# Aprendizaje Continuo — Proyecto gem5 GEMM

**Estudiante:** Saúl Quesada  
**Rol técnico en el equipo:** Líder del Experimento 4 (Procesamiento Multiprocesador — `O3CPU` multinúcleo)

---

## AC1: Diagnóstico de Competencias y Brechas Prioritarias

### 1. Matriz de Autoevaluación Inicial (Semana 1)

| Competencia | Desempeño observable | Nivel Inicial (0–3) | Justificación / Evidencia Inicial |
|---|---|:---:|---|
| 1. Comprensión del problema y modelo de costo | Identifica la pregunta del proyecto (presupuesto $\le 32$), la fórmula de costo y el rol de E1–E6. | 1 | Lectura inicial del enunciado y asignación como responsable del Experimento 4. |
| 2. Fundamentos de arquitectura | Explica cómo el ancho de emisión, ROB, SVE, multinúcleo y coherencia afectan GEMM. | 1 | Conocimientos teóricos de arquitectura y ley de Amdahl vistos en el curso. |
| 3. Configuración de gem5 | Configura gem5 en modo SE para ARMv8: tipo de CPU, número de núcleos y jerarquía de cachés. | 0 | Sin experiencia previa configurando scripts de `gem5-stdlib`. |
| 4. Preparación del entorno | Compila gem5 y cross-compila binarios AArch64 estáticos en Linux/WSL 2. | 0 | Sin experiencia previa compilando gem5 con `scons` ni `libm5.a` para ARM64. |
| 5. Ejecución de simulaciones | Ejecuta los barridos de E4 y verifica que cada corrida termine con `stats.txt` válido. | 0 | Sin simulaciones previas ejecutadas en gem5. |
| 6. Programación de cargas de trabajo | Implementa GEMM paralelo con `pthreads` y delimita la ROI con `m5ops`. | 1 | Manejo de C estándar, pero sin experiencia previa con `pthreads` estático en modo SE ni `m5ops`. |
| 7. Diseño experimental | Varía una variable a la vez (número de núcleos y tamaño $N$) manteniendo fijo el resto. | 1 | Experiencia básica en laboratorios previos, pendiente automatizar barridos en gem5. |
| 8. Recolección de resultados | Extrae de `stats.txt` únicamente el bloque de la ROI y lo exporta a CSV. | 0 | Desconocimiento inicial de los nombres de contadores de L2 privada vs. compartida en gem5. |
| 9. Análisis de métricas | Interpreta `simTicks`, speedup, eficiencia, fallos L2 y fracción serial de Amdahl. | 1 | Conocimiento teórico de la ley de Amdahl, pendiente aplicarlo a trazas reales. |
| 10. Diagnóstico y resolución de problemas | Resuelve errores de compilación cruzada, dependencias de toolchain y variables de entorno en WSL 2. | 1 | Uso previo de terminal Linux, sin experiencia depurando builds de simuladores. |
| 11. Reproducibilidad y gestión del trabajo | Mantiene ramas Git, scripts reproducibles y README para regenerar CSV y gráficos. | 1 | Uso básico de Git; pendiente trabajar con ramas por experimento y *Pull Requests*. |
| 12. Colaboración y comunicación técnica | Lidera E4, documenta bitácora y redacta su sección en LaTeX IEEE. | 2 | Experiencia previa redactando informes técnicos en LaTeX (IEEE). |

*(Escala: 0 = No lo ha hecho ni lo conoce; 1 = Lo conoce, pero necesita guía; 2 = Lo aplica con autonomía en casos conocidos; 3 = Lo aplica con dominio, resuelve imprevistos y puede enseñarlo).*

### 2. Brechas Prioritarias (Semana 1)

1. **Brecha 1: Compilar gem5 para ARM y la biblioteca `libm5.a` en WSL 2.**  
   *Justificación:* Nivel 0 en preparación del entorno; sin `gem5.opt` y el compilador cruzado AArch64 no era posible correr ninguna simulación de E4.  
   *Meta y evidencia:* Compilar `build/ARM/gem5.opt` (`v26.0.0.0`) y `util/m5/build/arm64/out/libm5.a`, validando su ejecución desde terminal con `GEM5_ROOT`.
2. **Brecha 2: Adaptar `configs/arm_se.py` a configuraciones multinúcleo y paralelizar GEMM de forma estable en modo SE.**  
   *Justificación:* El script base del repositorio soportaba solo 1 núcleo con L2 privada y OpenMP suele fallar por *syscalls* no implementadas en SE.  
   *Meta y evidencia:* Extender `configs/arm_se.py` con `-n`/`--cores` y `PrivateL1SharedL2CacheHierarchy`, implementar `src/gemm_pthreads.c` y comprobar igualdad de `checksum` entre 1 y 4 núcleos.
3. **Brecha 3: Automatizar la extracción de la ROI y el análisis cuantitativo bajo la Ley de Amdahl.**  
   *Justificación:* La rúbrica exige reproducibilidad mediante un único comando que genere CSV y gráficos.  
   *Meta y evidencia:* Crear `scripts/run_e4.sh`, `scripts/parse_e4.py` y `scripts/plot_e4.py` generando `results/e4.csv` y `results/e4_escalamiento.png`.

---

## AC2: Ficha de Vigilancia Tecnológica

### 1. Tecnología Emergente 1: Arquitecturas Heterogéneas `big.LITTLE` y Arm DynamIQ Shared Unit (DSU)
- **Descripción:** En procesadores ARM modernos, la unidad *DynamIQ Shared Unit* (DSU) reemplaza los antiguos clústeres rígidos, permitiendo integrar núcleos heterogéneos con cachés L1/L2 privadas y una caché L3 compartida escalable con soporte de coherencia por *snoop filter* en el mismo clúster.
- **Relevancia para el proyecto:** Explica cómo la industria resuelve el dilema evaluado en E4 y E6: combinar múltiples núcleos eficientes (ancho moderado, bajo costo de área) con una caché compartida de último nivel que minimice el tráfico a DRAM en cargas paralelas como GEMM.

### 2. Tecnología Emergente 2: Entornos de Simulación Modular con `gem5-stdlib` (v24–v26)
- **Descripción:** A partir de las versiones recientes de gem5, la biblioteca estándar (`gem5.components.*`) abstrae el ensamblado manual de puertos y buses mediante componentes intercambiables (`SimpleProcessor`, `PrivateL1SharedL2CacheHierarchy`, `SimpleBoard`).
- **Relevancia para el proyecto:** Permitió pasar de 1 núcleo a 8 núcleos en `configs/arm_se.py` con cambios mínimos y sin romper la compatibilidad con los experimentos E1–E3 del resto del equipo.

### 3. Recursos de Aprendizaje Seleccionados
- Documentación oficial de `gem5-stdlib` y modo *Syscall Emulation* (SE) para AArch64.
- Referencia de programación concurrente POSIX Threads (`pthread_create`, `pthread_join`) con enlace estático en `aarch64-linux-gnu-gcc`.
- Material del curso sobre la Ley de Amdahl, eficiencia paralela y jerarquías de memoria compartida.

---

## AC3: Bitácora de Aprendizaje Semanal

- **Semana 1–2 (Entorno y compilación en WSL 2):**
  - Se compiló `gem5.opt` (`v26.0.0.0`) para arquitectura ARM en WSL 2 (Ubuntu) y se persistió `GEM5_ROOT=$HOME/gem5` en `~/.bashrc`.
  - Se diagnosticó y corrigió el fallo `aarch64-linux-gnu-g++: not found` al compilar `libm5.a` instalando el paquete `g++-aarch64-linux-gnu`.
  - Se creó la rama `feat/e4-multiprocesador` a partir de `main` y se inspeccionaron `configs/arm_se.py`, `src/gemm_scalar.c` y `scripts/build.sh`.

- **Semana 3 (Implementación, validación y barrido de E4):**
  - Se modificó `configs/arm_se.py` agregando `-n`/`--cores` y seleccionando `PrivateL1SharedL2CacheHierarchy` cuando `cores > 1`.
  - Se implementó `src/gemm_pthreads.c` con partición estática por filas y ROI delimitada (`ROI_BEGIN()`/`ROI_END()`).
  - **Validación funcional:** se ejecutó `N = 16` en 1 y 4 núcleos (`O3CPU`, ancho 2), verificando terminación limpia e idéntico resultado (`checksum=-3.437500e+00`).
  - Se automatizó el barrido completo ($N \in \{64, 128\}$, $p \in \{1, 2, 4, 8\}$) en `scripts/run_e4.sh`, junto con `scripts/parse_e4.py` y `scripts/plot_e4.py`.
  - Se detectó que `PrivateL1PrivateL2CacheHierarchy` reporta `l2caches.overallMisses::total` mientras que la versión compartida usa `l2cache.overallMisses::total`; se ajustó la expresión regular (`l2caches?`) y se verificó que en $p = 1$ los 0 fallos L2 en la ROI corresponden a matrices ya calientes en la L2 de 512 KiB.
  - Se configuró la identidad de Git y se subió la rama `feat/e4-multiprocesador` mediante Personal Access Token.

- **Semana 4 (Documentación, integración y análisis E6):**
  - Se actualizó `README.md` con las instrucciones reproducibles de E4.
  - Se redactó la sección modular `report/sections/e4.tex` en formato IEEE y se integró la figura `report/figures/e4_escalamiento.png`.
  - Se aportaron los resultados de escalamiento (7.90× en 8 núcleos para $N = 128$, $f \approx 0.19\,\%$) para respaldar la asignación de presupuesto en E6.

- **Declaración de uso de IA:**
  - Se utilizó asistencia de IA para depurar errores de compilación cruzada en WSL 2, estructurar la adaptación multinúcleo de `configs/arm_se.py`, redactar los scripts de automatización (`run_e4.sh`, `parse_e4.py`, `plot_e4.py`) y dar formato IEEE a la sección de E4.
  - Todas las compilaciones, pruebas de validación (`checksum`), simulaciones de gem5 y métricas finales extraídas de `stats.txt` fueron ejecutadas y verificadas directamente en mi entorno local.

---

## AC4: Reflexión Crítica Individual

### 1. Contraste entre el Diagnóstico Inicial y el Estado Final (Semana 1 vs. Semana 4)

| Competencia | Inicial | Final | Evidencia de avance |
|---|:---:|:---:|---|
| Configuración de gem5 | 0 | 2 | Extensión multinúcleo de `configs/arm_se.py` con L2 compartida. |
| Preparación del entorno | 0 | 2 | Compilación completa de `gem5.opt` ARM y `libm5.a` en WSL 2. |
| Ejecución de simulaciones | 0 | 3 | Barrido completo de 8 corridas en E4 con verificación de ROI y `checksum`. |
| Programación de cargas de trabajo | 1 | 2 | Implementación estática en C con `pthreads` y `m5ops` (`src/gemm_pthreads.c`). |
| Recolección y análisis de métricas | 0–1 | 3 | Parser reproducible (`parse_e4.py`), gráfico (`plot_e4.py`) y ajuste por Ley de Amdahl. |
| Reproducibilidad y gestión Git | 1 | 2 | Flujo en rama dedicada `feat/e4-multiprocesador`, scripts de un comando y documentación en `README.md`. |

### 2. Evaluación Crítica de las Estrategias de Aprendizaje

1. **Validación rápida antes de barridos largos:** Correr primero $N = 16$ en 1 y 4 núcleos comparando el `checksum` permitió confirmar en segundos que la paralelización con `pthreads` en modo SE no tenía condiciones de carrera ni errores de partición antes de invertir tiempo en las simulaciones de $N = 128$.
2. **Inspección directa de `stats.txt`:** Verificar por qué aparecía `0` en los fallos L2 de 1 núcleo evitó asumir un error de lectura sin fundamento y permitió distinguir tanto el cambio de nombre del contador (`l2caches` vs. `l2cache`) como el efecto real de caché caliente tras la inicialización.
3. **Automatización desde el inicio:** Encadenar `run_e4.sh` → `parse_e4.py` → `plot_e4.py` aseguró que cualquier corrección en el análisis se reflejara en el CSV y el gráfico sin transcripción manual propensa a errores.

### 3. Plan de Mejora Transferible ante una Próxima Tecnología Nueva

1. **Verificar dependencias completas antes de compilar:** Revisar desde el día 1 la lista completa de compiladores cruzados (`gcc` y `g++`) y variables de entorno (`~/.bashrc`) para evitar bloqueos a mitad del *build*.
2. **Separar siempre validación funcional de medición de rendimiento:** Mantener un caso pequeño de prueba automatizado que valide exactitud matemática (`checksum`) antes de lanzar barridos paramétricos.
3. **Documentar en paralelo al desarrollo:** Registrar en la bitácora y en el `README.md` cada comando validado en el mismo momento en que funciona, reduciendo la carga al final del proyecto.
