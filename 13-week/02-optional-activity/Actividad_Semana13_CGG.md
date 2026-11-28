# Actividad Práctica — Semana 13
## Diseña un dashboard

**Estudiante:** Cristhian Gaitán Guzmán
**Programa:** Facultad de Ingeniería, Corporación Universitaria del Huila (CORHUILA)
**Asignatura:** Ciencia de Datos (Cód. 69109) · Pénsum 40D · Grupo 1
**Docente:** Jesús Ariel Gonzáles Bonilla
**Unidad / Corte:** Unidad 3 — Análisis temporal, visualización y optimización · Semana 13 · Corte 3
**Tipo:** Formativa, opcional, sin nota en Moodle · individual · periodo 2026-B
**Fecha:** Noviembre de 2026

---

## 1. Proceso elegido

**Mantenimiento predictivo de la planta de Siemens**, el mismo caso de las Semanas 1 a 12. La decisión que debe apoyar el tablero es: **¿a qué equipo hay que intervenir primero y por qué?**

Para que el boceto no sea un dibujo vacío, los valores que muestra salen de los datos del caso (las predicciones de riesgo de la Semana 7 y las lecturas de la Semana 10). Siguen siendo **datos sintéticos e ilustrativos**.

| Punto de la guía | Pts | Dónde se resuelve |
|---|---|---|
| KPIs con objetivo | 40 | §2 |
| Boceto (gráficos + filtros) | 40 | §3 y §4 |
| Jerarquía visual justificada | 20 | §5 |

## 2. Los 3 KPIs, con su objetivo

| KPI | Fórmula | Meta | Valor actual | Estado |
|---|---|---|---|---|
| **1 · Equipos con riesgo Alto** | Cantidad de equipos cuya última probabilidad de falla es ≥ 0,70 | 0 equipos | **2 de 6** (`COM-B-003`, `MEZ-C-006`) | No cumple |
| **2 · % de lecturas de temperatura sobre el umbral** | 100 × lecturas de temperatura ≥ 70 °C ÷ total de lecturas de temperatura | ≤ 5 % | **17,3 %** (29 de 168) | No cumple |
| **3 · Equipos con vibración sobre el umbral** | Cantidad de equipos con vibración promedio ≥ 4,5 mm/s | 0 equipos | **1 de 6** (`COM-B-003`: 5,5 mm/s) | No cumple |

**Por qué estos tres.** El KPI 1 es el de **decisión**: resume el modelo de riesgo y dice dónde actuar. Los KPI 2 y 3 son de **evidencia**: miden las señales físicas (temperatura y vibración) que alimentan o confirman ese riesgo, y son los que el técnico puede verificar en el equipo. Los tres se calculan con datos que ya existen en el caso, y las definiciones están también en `salida/kpis.csv`.

**Supuestos (de ilustración, no normas):** el umbral de 70 °C y los niveles de riesgo 0,40 y 0,70 son los de la Semana 10; el umbral de vibración de 4,5 mm/s y la meta de ≤ 5 % de lecturas calientes son **nuevos en esta semana y los fijé yo**. Con datos reales los dictaría el fabricante o la norma del equipo.

## 3. Boceto del dashboard

![Boceto del dashboard](salida/boceto_dashboard.png)

| KPI | Gráfico que lo acompaña | Por qué ese gráfico |
|---|---|---|
| **1 · Riesgo Alto** | Barras horizontales ordenadas por probabilidad de falla, con las líneas de 0,40 y 0,70 y un círculo vacío con la predicción anterior | Es una comparación entre equipos; el círculo muestra la tendencia sin añadir otro gráfico |
| **2 · % temperatura sobre el umbral** | Líneas de la temperatura diaria por equipo, con el `COM-B-003` resaltado y la línea de 70 °C | Es una variable en el tiempo; se ve cuándo empezó a subir |
| **3 · Vibración sobre el umbral** | Barras horizontales ordenadas contra la línea de 4,5 mm/s | Es otra comparación entre equipos contra un límite |

Cada gráfico tiene un título que dice el hallazgo (el criterio de la Semana 12).

## 4. Filtros

| Filtro | Valores | Afecta a |
|---|---|---|
| **Fecha** | Rango de días (por defecto 21 a 30 de septiembre de 2026) | KPI 2 y 3 y sus gráficos; el KPI 1 usa la última predicción dentro del rango |
| **Línea** | Línea A (Ensamble), B (Estampado), C (Empaque) | Todo el tablero (se obtiene cruzando `equipo` con `linea_produccion`) |
| **Equipo** | Los 6 equipos | Todo el tablero |
| **Tipo de equipo** | Motor, bomba, compresor, mezcladora | Todo el tablero |

La guía menciona "planta" y "producto" como ejemplos. Aquí **no aplican**: el caso tiene una sola planta y los datos son por equipo, no por producto; los reemplacé por Línea y Tipo de equipo, que sí existen en el modelo de datos.

## 5. Jerarquía visual: qué va arriba y por qué

1. **Encabezado y filtros, arriba y pequeños.** Definen el alcance (qué fechas y qué equipos) sin competir con las cifras.
2. **Fila de tarjetas KPI, justo debajo.** Responde en pocos segundos "¿cómo estamos frente a la meta?". Van en orden de importancia de izquierda a derecha, porque la vista empieza arriba a la izquierda: primero el KPI 1 (el de decisión) y luego los dos de evidencia.
3. **Gráficos debajo, en el mismo orden que las tarjetas.** El del KPI 1 es el **más grande** (la mitad del ancho y casi todo el alto) porque responde la pregunta principal; los de los KPI 2 y 3 van apilados a la derecha, más pequeños, como apoyo.
4. **Color con propósito.** El rojo se reserva para lo que incumple una meta o un umbral, y el gris para el resto. Además, **el mismo equipo es rojo en los tres gráficos**, así se ve de un vistazo que las tres señales apuntan al `COM-B-003`.

## 6. Qué se verificó (y qué no)

| Verificación | Resultado |
|---|---|
| `python dashboard_s13.py` ejecutado dos veces | Salida idéntica (misma suma MD5 del boceto y de `kpis.csv`); coincide con `salida_esperada.txt` |
| Cifras del boceto | Calculadas desde los datos; el script usa `assert` para confirmar lo que dicen los títulos (quiénes están en riesgo Alto, que ambos subieron más de 0,2, que ningún otro equipo pasa de 70 °C y que solo uno supera la vibración) |
| Boceto | Revisado visualmente |
| **Límite del diseño** | Los tres KPIs apuntan al mismo equipo, así que aportan información parecida; con datos reales faltaría un KPI de **resultado** (paradas no planificadas o tiempo medio entre fallas), que aquí no se puede calcular porque el caso no tiene registro de paradas |
| **No verificado** | Que los umbrales y metas sean los de un equipo real; que el tablero se vea igual en Power BI (esto es un boceto hecho con matplotlib) |

Probado con Python 3.12.3, pandas 3.0.2, numpy 2.4.4 y matplotlib 3.10.8.

## Conclusión

El tablero está pensado para una decisión (a qué equipo intervenir) y no solo para mostrar datos: un KPI de decisión arriba a la izquierda, dos de evidencia a su lado, y cada uno con su gráfico, su meta y un color que dice si se cumple. El ejercicio también deja ver una limitación honesta: cuando todos los indicadores señalan al mismo equipo, el tablero confirma pero no descubre nada nuevo, y por eso habría que sumar un indicador de resultado.

## Entrega

- **Carpeta:** `13-week/02-optional-activity/`
- **Archivos:** este documento, `dashboard_s13.py`, `requirements.txt`, `salida_esperada.txt`, `datos/` (lecturas, predicciones de riesgo, equipos y líneas) y `salida/` (`boceto_dashboard.png` y `kpis.csv`).
- **Cómo reproducir:** `cd 13-week/02-optional-activity` · `pip install -r requirements.txt` · `python dashboard_s13.py`
- `git add .` · `git commit -m "Entrega actividad opcional semana 13"` · `git push`
- Recuerda tener tu repo de perfil con el bloque CONFIG (`FULL_NAME` + `GITHUB_USER`).
- Actividad formativa y opcional (sin nota en Moodle).

## Referencias

[1] S. Few, *Information Dashboard Design: The Effective Visual Communication of Data*. Sebastopol, CA, USA: O'Reilly Media, 2006.

[2] C. Knaflic, *Storytelling with Data: A Data Visualization Guide for Business Professionals*. Hoboken, NJ, USA: Wiley, 2015.

[3] J. D. Hunter, "Matplotlib: A 2D graphics environment," *Comput. Sci. Eng.*, vol. 9, no. 3, pp. 90–95, 2007.
