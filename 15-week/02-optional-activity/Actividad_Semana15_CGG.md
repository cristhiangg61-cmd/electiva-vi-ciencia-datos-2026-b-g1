# Actividad Práctica — Semana 15
## Storytelling del proyecto final

**Estudiante:** Cristhian Gaitán Guzmán
**Programa:** Facultad de Ingeniería, Corporación Universitaria del Huila (CORHUILA)
**Asignatura:** Ciencia de Datos (Cód. 69109) · Pénsum 40D · Grupo 1
**Docente:** Jesús Ariel Gonzáles Bonilla
**Unidad / Corte:** Unidad 3 — Análisis temporal, visualización y optimización · Semana 15 · Corte 3
**Tipo:** Formativa, opcional, sin nota en Moodle · individual · periodo 2026-B
**Fecha:** Noviembre de 2026

---

## 1. Alcance

La guía pide el storytelling de "tu proyecto". Usé el **caso de mantenimiento predictivo de Siemens**, el hilo que recorre las Semanas 1 a 14, porque es el que ya tiene un tablero con KPIs (Semana 13), datos de sensores y predicciones de riesgo. Todas las cifras son de datos **sintéticos e ilustrativos**.

> **Si tu proyecto de aula es otra empresa:** la estructura (contexto → pregunta → hallazgo → recomendación) y los dos scripts sirven igual, pero el contenido hay que reemplazarlo con tus datos. El comprimido que revisé no incluye la ficha ni el cuaderno del proyecto de aula (Fase 0, FO-IV-159), así que no pude usarlos.

| Punto de la guía | Pts | Dónde se resuelve |
|---|---|---|
| Storytelling (contexto → recomendación) | 55 | §2 y `salida/storytelling_1_pagina.pdf` |
| Títulos con conclusión | 20 | §3 |
| Recomendación accionable | 25 | §2, "Recomendación" |
| (Opcional) 2 minutos explicando el tablero | — | §5: dejé el guion; **no grabé el video** |

## 2. La historia (1 página)

La versión de una sola página, con el gráfico clave incluido, está en **`salida/storytelling_1_pagina.pdf`** (el script comprueba que ocupa exactamente 1 página). El mismo texto:

#### El COM-B-003 es el equipo que hay que intervenir primero

*Storytelling del proyecto · Mantenimiento predictivo, planta Siemens (caso ilustrativo con datos sintéticos)*

**Contexto.** En la planta hay 6 equipos en 3 líneas con sensores IoT de temperatura y vibración, y un modelo que calcula la probabilidad de falla de cada uno. En la última predicción (29/09/2026) dos equipos quedaron en riesgo Alto, pero el riesgo por sí solo no dice cuál atender primero ni si la alerta tiene respaldo en lo que miden los sensores.

**Pregunta.** ¿A qué equipo hay que intervenir primero y qué tan seguros estamos de que lo necesita?

**Hallazgo.** El compresor COM-B-003 (Línea B, Estampado) es el único equipo que incumple a la vez las tres metas del tablero. Su riesgo pasó de 0,64 a 0,91 en dos semanas; promedia 78,5 °C, 12,8 °C más que el siguiente equipo; subió de 74,8 a 83,6 °C en 10 días (unos 1,0 °C por día) y su vibración promedio es de 5,5 mm/s frente a un umbral de 4,5. Las tres señales apuntan al mismo equipo. El MEZ-C-006 también está en riesgo Alto (0,78), pero su temperatura (57,8 °C) y su vibración (3,5 mm/s) son normales: su alerta viene solo del modelo y está sin confirmar.

![Gráfico clave](salida/grafico_clave.png)

*Gráfico clave: temperatura promedio diaria de los 6 equipos, 21 al 30 de septiembre de 2026.*

**Recomendación.**

1. **Intervenir primero el COM-B-003.** El responsable de mantenimiento de la Línea B programa su inspección dentro de los 2 días siguientes a este reporte.
2. **Confirmar o descartar el MEZ-C-006.** Inspección en sitio (temperatura y vibración) dentro de 7 días; si no hay anomalía, se registra como falsa alarma para recalibrar el modelo.
3. **Cómo sabremos que funcionó.** A los 14 días, el tablero debe mostrar el COM-B-003 con temperatura diaria bajo 70 °C y vibración bajo 4,5 mm/s, y los tres KPI en meta: 0 equipos con riesgo Alto, no más de 5 % de lecturas sobre 70 °C y 0 equipos con vibración sobre el umbral.

*Los plazos (2, 7 y 14 días), los responsables y los umbrales (70 °C y 4,5 mm/s) son supuestos de ilustración. El caso no tiene datos de costos ni de paradas, por lo que no se estima un ahorro.*

## 3. Revisión de títulos del dashboard

Revisé las 7 vistas del tablero de la Semana 13: el encabezado, las 3 tarjetas de KPI y los 3 gráficos. Un título "con conclusión" dice qué se descubre, no solo qué variable se muestra.

| Vista | Título antes (Semana 13) | ¿Dice la conclusión? | Cambio |
|---|---|---|---|
| **Encabezado** | «Mantenimiento predictivo · Planta Siemens (caso ilustrativo)» | **No**: es un rótulo | «Solo el COM-B-003 incumple riesgo, temperatura y vibración: se interviene primero» |
| **Tarjetas KPI 1, 2 y 3** | Nombre del KPI + valor + «No cumple» | **Parcial**: dicen el estado, no quién | Se agregó «Quién:» con los equipos que incumplen |
| **Gráfico de riesgo** | «COM-B-003 y MEZ-C-006 están en riesgo Alto, y ambos subieron más de 0,2 en dos semanas» | Sí | Sin cambio |
| **Gráfico de temperatura** | «El COM-B-003 sube de 74,8 a 83,6 °C en 10 días; ningún otro equipo pasa de 70 °C» | Sí | Sin cambio |
| **Gráfico de vibración** | «Solo el COM-B-003 supera el umbral de vibración (5,5 frente a 4,5 mm/s)» | Sí | Sin cambio |

![Dashboard revisado](salida/dashboard_revisado.png)

El titular dice «solo el COM-B-003» porque el script lo comprueba con un `assert`: la intersección de los equipos que incumplen los tres KPIs es exactamente ese compresor.

## 4. Gráfico clave

![Gráfico clave](salida/grafico_clave.png)

Elegí la temperatura diaria porque es la evidencia que más se entiende de un vistazo (una línea que se separa del grupo y cruza el umbral) y sostiene el hallazgo principal. Lleva el hallazgo en el título, el equipo crítico en rojo y el resto en gris, como en las Semanas 12 y 13.

## 5. Guion para grabar 2 minutos (opcional)

Se lee en unos 2 minutos a ritmo tranquilo (unas 250 palabras). Va en el orden en que se recorre el tablero:

> *«Este tablero responde una pregunta: ¿a qué equipo de la planta hay que intervenir primero? El titular ya lo dice: solo el COM-B-003 incumple a la vez riesgo, temperatura y vibración.*
>
> *Arriba están los filtros: fecha, línea, equipo y tipo de equipo. Cambian todo el tablero a la vez.*
>
> *Debajo, tres tarjetas con los indicadores. Primero, equipos con riesgo Alto: hay 2 de 6, y la meta es cero. Segundo, el 17,3 % de las lecturas de temperatura pasa de 70 grados, cuando la meta es 5 % o menos, y todas son del COM-B-003. Tercero, la vibración: un equipo de seis supera el umbral, el mismo compresor.*
>
> *En el gráfico grande de la izquierda está el riesgo. El COM-B-003 está en 0,91 y el MEZ-C-006 en 0,78, y los dos subieron más de 0,2 en dos semanas. Pero ojo con el segundo: arriba a la derecha, la temperatura muestra al COM-B-003 subiendo de 74,8 a 83,6 grados en diez días, y abajo, la vibración también lo señala. El MEZ-C-006 aparece normal en ambas.*
>
> *Mi recomendación: intervenir primero el COM-B-003, con inspección en los dos días siguientes; confirmar o descartar el MEZ-C-006 en una semana; y a los catorce días revisar este mismo tablero, que debe mostrar el compresor bajo 70 grados y 4,5 de vibración. Los plazos y umbrales son supuestos del caso.»*

## 6. Qué se verificó (y qué no)

| Verificación | Resultado |
|---|---|
| `python storytelling_s15.py` ejecutado dos veces | Imágenes, narrativa y `kpis.csv` idénticos (misma suma MD5); coincide con `salida_esperada.txt` |
| La narrativa cabe en 1 página | Comprobado con `assert` sobre el PDF y revisado visualmente |
| Cifras del texto | Calculadas desde los datos (no escritas a mano); el script usa `assert` para lo que afirma el relato: un segundo equipo en riesgo Alto, temperatura del `COM-B-003` siempre sobre 70 °C y un único equipo que incumple los tres KPIs |
| Gráficos | Revisados visualmente |
| **No verificado** | Los plazos de 2, 7 y 14 días, el responsable de la Línea B y los umbrales de 70 °C y 4,5 mm/s son **supuestos míos**; el caso no tiene datos de costos ni de paradas, así que la recomendación no estima ahorro; no grabé el video |

Probado con Python 3.12.3, pandas 3.0.2, numpy 2.4.4, matplotlib 3.10.8 y reportlab 4.4.10.

## Conclusión

Una buena historia de datos no repite los gráficos: **elige uno y le da un significado**. Aquí el hallazgo no es "hay dos equipos en riesgo Alto" sino "uno tiene respaldo físico y el otro no", y de ahí sale una recomendación con responsable, plazo y una forma de verificar si funcionó. Revisar los títulos del tablero mostró que los gráficos ya decían la conclusión, pero el encabezado y las tarjetas solo la insinuaban.

## Entrega

- **Carpeta:** `15-week/02-optional-activity/`
- **Archivos:** este documento, `storytelling_s15.py`, `dashboard_s15.py`, `requirements.txt`, `salida_esperada.txt`, `datos/` y `salida/` (PDF de 1 página, gráfico clave, dashboard revisado, `narrativa.md` y `kpis.csv`).
- **Cómo reproducir:** `cd 15-week/02-optional-activity` · `pip install -r requirements.txt` · `python storytelling_s15.py`
- `git add .` · `git commit -m "Entrega actividad opcional semana 15"` · `git push`
- Recuerda tener tu repo de perfil con el bloque CONFIG (`FULL_NAME` + `GITHUB_USER`).
- Actividad formativa y opcional (sin nota en Moodle).

## Referencias

[1] C. Knaflic, *Storytelling with Data: A Data Visualization Guide for Business Professionals*. Hoboken, NJ, USA: Wiley, 2015.

[2] S. Few, *Information Dashboard Design: The Effective Visual Communication of Data*. Sebastopol, CA, USA: O'Reilly Media, 2006.

[3] J. D. Hunter, "Matplotlib: A 2D graphics environment," *Comput. Sci. Eng.*, vol. 9, no. 3, pp. 90–95, 2007.
