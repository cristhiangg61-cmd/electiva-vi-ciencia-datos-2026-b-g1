# Actividad Práctica — Semana 12
## Rediseña un gráfico

**Estudiante:** Cristhian Gaitán Guzmán
**Programa:** Facultad de Ingeniería, Corporación Universitaria del Huila (CORHUILA)
**Asignatura:** Ciencia de Datos (Cód. 69109) · Pénsum 40D · Grupo 1
**Docente:** Jesús Ariel Gonzáles Bonilla
**Unidad / Corte:** Unidad 3 — Análisis temporal, visualización y optimización · Semana 12 · Corte 3
**Tipo:** Formativa, opcional, sin nota en Moodle · individual · periodo 2026-B
**Fecha:** Noviembre de 2026

---

## 1. El gráfico y la pregunta

Seguimos con el caso de mantenimiento predictivo de Siemens. El gráfico responde la pregunta de la consulta Q1 de la Semana 10: **¿qué equipo opera más caliente y cuánto se aleja del resto?** Los datos son la temperatura promedio de los 6 equipos en 168 lecturas (21 al 30 de septiembre de 2026), sintéticas e ilustrativas, las mismas de la Semana 10.

El gráfico "antes" **lo construí a propósito con errores típicos** (la guía permite "elegir un gráfico mal hecho o crear uno"); no es el de ningún compañero ni de una publicación.

| Punto de la guía | Pts | Dónde se resuelve |
|---|---|---|
| Diagnóstico del problema | 25 | §3 |
| Rediseño (principios aplicados) | 50 | §4 |
| Justificación | 25 | §5 |
| Requisito: antes/después en imágenes | — | §2 · `salida/` |

## 2. Antes y después

![Antes y después](salida/comparacion_antes_despues.png)

Por separado: `salida/grafico_antes.png` y `salida/grafico_despues.png`.

## 3. Diagnóstico del gráfico "antes"

| # | Problema | Por qué es un problema aquí |
|---|---|---|
| 1 | **Gráfico equivocado: una torta de temperaturas** | La torta muestra partes de un todo, y sumar seis temperaturas no da un todo con sentido físico. El "20,7 %" del `COM-B-003` es una proporción **de nada**. |
| 2 | **No deja ver el hallazgo** | El equipo con problema (78,5 °C) se ve apenas más grande que los demás (entre 54,8 y 65,6 °C). El ojo compara ángulos y áreas, no longitudes, y las diferencias reales se pierden. |
| 3 | **Sombra y rebanadas separadas** | Son adornos que deforman la lectura de cada rebanada y no aportan información. |
| 4 | **Color sin propósito** | Seis colores arcoíris con la misma intensidad: nada guía la vista hacia el único equipo importante. |
| 5 | **Sin título, sin unidades y sin referencia** | No dice qué se mide, en qué unidad ni contra qué comparar (falta el umbral de 70 °C). El lector no sabe qué concluir. |

## 4. Rediseño: principios aplicados

| Principio (guía) | En el "antes" | En el "después" |
|---|---|---|
| **Gráfico correcto** | Torta de temperaturas | Barras horizontales, ordenadas de mayor a menor: se comparan longitudes y los nombres de los equipos caben sin rotar |
| **Escala honesta** | Porcentajes sin sentido | Eje desde 0 (las barras codifican su largo, así que no se trunca), valor escrito en cada barra y fuente con n de lecturas |
| **Título con conclusión** | Sin título | «Solo el compresor COM-B-003 supera los 70 °C: promedia 78,5 °C, 12,8 °C más que el siguiente equipo» |
| **Color con propósito** | Arcoíris | Gris para los equipos normales y **rojo solo para el que requiere acción**; una línea punteada marca el umbral de 70 °C |

Además se quitaron la sombra y la separación de rebanadas, se agregó la unidad (°C) en el eje, y el título, el número de lecturas y la fecha ya acompañan al gráfico.

## 5. Justificación (3–4 líneas)

Cambié la torta por barras horizontales ordenadas porque la pregunta es una **comparación** entre equipos, no una distribución de un total, y las barras permiten comparar longitudes con precisión. El eje parte de 0 y cada barra lleva su valor, así que la diferencia visual corresponde a la diferencia real (78,5 °C frente a 65,6 °C del siguiente). Reservé el rojo para el `COM-B-003` y marqué el umbral de 70 °C para que la vista vaya directo a lo que importa, y escribí el hallazgo en el título para que el gráfico se entienda sin explicación. **Limitación honesta:** 0 °C es una referencia convencional en la escala Celsius, por eso la línea del umbral es la comparación con significado para el caso; y el contraste es tan limpio porque los datos son sintéticos con una deriva programada en ese compresor.

## 6. Qué se verificó (y qué no)

| Verificación | Resultado |
|---|---|
| `python grafico_s12.py` ejecutado dos veces | Salida idéntica y las 3 imágenes tienen la misma suma MD5; coincide con `salida_esperada.txt` |
| Cifras del título (78,5 °C y 12,8 °C) | Calculadas desde los datos en el script, con `assert` de que solo un equipo supera 70 °C |
| Gráficos | Revisados visualmente (se corrigió una etiqueta que el umbral atravesaba) |
| **No verificado** | Que el umbral de 70 °C sea el de un compresor real; cómo se vería con más equipos (con 20 o más conviene un gráfico distinto) |

Probado con Python 3.12.3, pandas 3.0.2, numpy 2.4.4 y matplotlib 3.10.8.

## Conclusión

Con los mismos seis números, el gráfico "antes" esconde el hallazgo y el "después" lo muestra en un vistazo. El cambio no fue de estética: fue elegir la forma que corresponde a la pregunta (comparar), una escala que no exagera ni oculta, y un color que dice dónde mirar.

## Entrega

- **Carpeta:** `12-week/02-optional-activity/`
- **Archivos:** este documento, `grafico_s12.py`, `requirements.txt`, `salida_esperada.txt`, `datos/lecturas_listas_s10.csv` y `salida/` (3 imágenes).
- **Cómo reproducir:** `cd 12-week/02-optional-activity` · `pip install -r requirements.txt` · `python grafico_s12.py`
- `git add .` · `git commit -m "Entrega actividad opcional semana 12"` · `git push`
- Recuerda tener tu repo de perfil con el bloque CONFIG (`FULL_NAME` + `GITHUB_USER`).
- Actividad formativa y opcional (sin nota en Moodle).

## Referencias

[1] S. Few, *Show Me the Numbers: Designing Tables and Graphs to Enlighten*, 2nd ed. Burlingame, CA, USA: Analytics Press, 2012.

[2] C. Knaflic, *Storytelling with Data: A Data Visualization Guide for Business Professionals*. Hoboken, NJ, USA: Wiley, 2015.

[3] J. D. Hunter, "Matplotlib: A 2D graphics environment," *Comput. Sci. Eng.*, vol. 9, no. 3, pp. 90–95, 2007.
