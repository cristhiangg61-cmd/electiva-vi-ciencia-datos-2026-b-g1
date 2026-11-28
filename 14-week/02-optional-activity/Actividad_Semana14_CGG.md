# Actividad Práctica — Semana 14
## Optimiza una consulta (Opción A · SQL)

**Estudiante:** Cristhian Gaitán Guzmán
**Programa:** Facultad de Ingeniería, Corporación Universitaria del Huila (CORHUILA)
**Asignatura:** Ciencia de Datos (Cód. 69109) · Pénsum 40D · Grupo 1
**Docente:** Jesús Ariel Gonzáles Bonilla
**Unidad / Corte:** Unidad 3 — Análisis temporal, visualización y optimización · Semana 14 · Corte 3
**Tipo:** Formativa, opcional, sin nota en Moodle · individual · periodo 2026-B
**Fecha:** Noviembre de 2026

---

## 1. Opción elegida y alcance

Elegí la **Opción A (SQL)**, porque se puede ejecutar y medir con el esquema que ya construimos en las Semanas 6 y 10 (SQLite). La Opción B (medidas DAX) necesita Power BI Desktop y no la hice.

**Pregunta de negocio:** ¿cuál fue la serie de temperatura del compresor `COM-B-003` en septiembre de 2026? Es la serie que alimenta el gráfico del KPI 2 del tablero de la Semana 13.

> **Nota sobre los datos.** La base de la Semana 10 tiene 338 lecturas, y con tan pocas filas cualquier consulta responde al instante, así que no se vería ninguna diferencia. Por eso el script construye una base **sintética** con el mismo esquema y **630.720 lecturas** (12 sensores, una lectura cada 10 minutos, de octubre de 2025 a septiembre de 2026; 52.560 lecturas por sensor). No son las lecturas reales de la Semana 10 ni la serie de la Semana 11: es un volumen de prueba, con semilla fija.

| Punto de la guía | Pts | Dónde se resuelve |
|---|---|---|
| Solución (SQL correcta) | 55 | §2 y §3 · `consultas_s14.sql` |
| Explicación de la mejora | 30 | §4 y §5 |
| Buenas prácticas | 15 | §6 |

## 2. Antes: la consulta lenta

```sql
SELECT *
FROM   lectura_sensor AS l
JOIN   sensor         AS s ON s.id_sensor = l.id_sensor
JOIN   equipo         AS e ON e.id_equipo = s.id_equipo
JOIN   tipo_medicion  AS t ON t.id_tipo_medicion = s.id_tipo_medicion
WHERE  e.codigo = 'COM-B-003'
  AND  t.nombre = 'temperatura'
  AND  strftime('%Y-%m', l.fecha_hora) = '2026-09'
ORDER  BY l.fecha_hora;
```

Tiene los dos problemas que señala la guía:

1. **`SELECT *`:** trae las **18 columnas** de las cuatro tablas por cada fila (datos del sensor, del equipo y del tipo de medición que se repiten 4.320 veces), cuando el gráfico solo necesita 2: la fecha y el valor.
2. **Función sobre la columna en el `WHERE`:** `strftime(...)` obliga a calcular el mes de cada lectura, y un índice no se puede usar para buscar el resultado de una función. Su plan de ejecución solo puede buscar por sensor (`id_sensor=?`), así que **recorre las 52.560 lecturas del sensor** para quedarse con 4.320.

## 3. Después: la consulta reescrita

```sql
SELECT l.fecha_hora, l.valor
FROM   lectura_sensor AS l
JOIN   sensor         AS s ON s.id_sensor = l.id_sensor
JOIN   equipo         AS e ON e.id_equipo = s.id_equipo
JOIN   tipo_medicion  AS t ON t.id_tipo_medicion = s.id_tipo_medicion
WHERE  e.codigo = 'COM-B-003'
  AND  t.nombre = 'temperatura'
  AND  l.fecha_hora >= '2026-09-01' AND l.fecha_hora < '2026-10-01'
ORDER  BY l.fecha_hora;
```

| Cambio | Qué hace |
|---|---|
| **Solo las columnas necesarias** | `l.fecha_hora, l.valor` en lugar de `*`: de 18 a 2 columnas por fila |
| **Filtro por rango** | Compara la columna **tal cual** con dos fechas (límite inferior incluido y superior excluido). Así el motor puede saltar directo al mes buscado |
| **Índice** | No hizo falta crear uno: la Semana 6 ya definió `idx_lectura_sensor_tiempo (id_sensor, fecha_hora)`, y esta consulta por fin puede aprovecharlo. Probé además uno nuevo (§5) |

El plan de ejecución lo confirma: antes `SEARCH l USING INDEX idx_lectura_sensor_tiempo (id_sensor=?)`; después `(id_sensor=? AND fecha_hora>? AND fecha_hora<?)`. Los planes completos están en `salida/planes.txt`.

## 4. Evidencia: medición de cada cambio por separado

Cada variante se ejecutó 7 veces (se descarta la primera) y se reporta la **mediana**. El script comprueba que **las 6 variantes devuelven exactamente las mismas 4.320 lecturas**: optimizar no puede cambiar el resultado.

| Variante | Columnas | Mediana (ms) | Veces más rápida que la original |
|---|---:|---:|---:|
| **V0 · Original** (`SELECT *` + `strftime`) | 18 | 28,0 | 1,0 |
| V1 · Solo columnas necesarias | 2 | 17,5 | 1,6 |
| V2 · Solo filtro por rango | 18 | 13,2 | 2,1 |
| **V3 · Columnas + rango (la reescritura)** | 2 | **3,5** | **8,0** |
| V3 sobre una copia **sin ningún índice** | 2 | 25,8 | 1,1 |
| V4 · V3 + índice cubriente nuevo `(id_sensor, fecha_hora, valor)` | 2 | 2,6 | 11,0 |

Tabla completa (con mínimo y máximo) en `salida/mediciones.csv`.

## 5. Explicación de la mejora

- **La reescritura baja la consulta de 28 a 3,5 ms (unas 8 veces).** Con el rango, el motor busca directamente las 4.320 lecturas del mes en el índice en lugar de revisar las 52.560 del sensor.
- **Los dos cambios juntos rinden mucho más que por separado** (1,6 y 2,1 veces cada uno, 8 veces juntos). No comprobé la causa; mi hipótesis es que, cuando el rango ya limita la búsqueda, el costo que queda es leer y empaquetar las 18 columnas de cada fila de salida, y ahí `SELECT *` pesa más. Además, el plan cambió de orden entre variantes, así que no atribuyo la ganancia de V1 solo al ancho de fila.
- **El índice solo sirve si la consulta puede usarlo.** La misma V3 sobre una copia **sin índices** tarda 25,8 ms, casi lo mismo que la original: el rango por sí solo no basta, hay que tener el índice. Y el índice que ya existía no ayudaba a la consulta original porque `strftime()` lo inutilizaba para el filtro de fecha.
- **¿Vale la pena el índice nuevo?** Aquí **no lo recomiendo**. Baja de 3,5 a 2,6 ms (una diferencia que ya está cerca del ruido entre corridas), ocupa **25 MB** y hay que actualizarlo en cada lectura nueva, y esta tabla recibe una lectura cada 10 minutos por sensor. Solo lo crearía si esta consulta se ejecutara muchas veces por minuto.

## 6. Buenas prácticas aplicadas

| Práctica | Cómo se aplicó |
|---|---|
| **Pedir solo las columnas necesarias** | 18 columnas pasan a 2 |
| **No poner funciones sobre la columna filtrada** (condición "sargable") | `strftime(columna)` se reemplaza por un rango sobre la columna |
| **Rango con límite superior excluido** | `< '2026-10-01'` en vez de `<= '2026-09-30 23:59:59'`, que dejaría fuera lecturas con fracciones de segundo |
| **Índices con criterio** | Se aprovechó el existente y se midió el costo del nuevo antes de recomendarlo |
| **Medir y comprobar el resultado** | Mediana de 7 ejecuciones, plan de ejecución y comparación fila a fila entre variantes |

## 7. Qué se verificó (y qué no)

| Verificación | Resultado |
|---|---|
| Las 6 variantes devuelven lo mismo | Comprobado con `assert` (4.320 lecturas idénticas) |
| El índice nuevo se creó y el plan lo usa | Comprobado con `assert` |
| La base se regenera idéntica | Borré `bd/` y la reconstruí en otra carpeta: mismas 630.720 filas, misma suma de valores y mismo rango de fechas |
| Los tiempos | **Varían de una corrida a otra** (en otra corrida la V4 dio 3,1 ms y la copia sin índices 31,0 ms); las conclusiones (orden de las variantes y el efecto del rango) se mantuvieron |
| **No verificado** | PostgreSQL (los tiempos y planes son de SQLite 3.45; en PostgreSQL el equivalente sería `EXPLAIN ANALYZE` y `to_char()` o `date_trunc()` en lugar de `strftime()`, con el mismo principio, pero no lo medí); datos reales de planta; cómo escala con más años de historia (lo esperable es que la original crezca con la tabla y la reescrita no, pero no lo medí) |

Probado con Python 3.12.3, pandas 3.0.2, numpy 2.4.4 y SQLite 3.45.1.

## Conclusión

La mejora no vino de un truco sino de dos hábitos: **pedir solo lo que se usa** y **filtrar de modo que el índice pueda trabajar**. Con la reescritura la consulta pasó de 28 a 3,5 ms con el mismo resultado, y el índice nuevo, que a simple vista parecía la solución obvia, resultó no valer su costo en este caso. Medir antes de recomendar evitó añadir 25 MB y más trabajo en cada escritura por una ganancia mínima.

## Entrega

- **Carpeta:** `14-week/02-optional-activity/`
- **Archivos:** este documento, `consultas_s14.sql`, `optimizar_s14.py`, `requirements.txt`, `.gitignore`, `salida_esperada.txt`, `datos/` (equipos y líneas) y `salida/` (`mediciones.csv` y `planes.txt`).
- **La base de datos no se sube** (pesa unos 62 MB): el script la genera sola en `bd/` la primera vez (unos 2 segundos) y `.gitignore` la excluye.
- **Cómo reproducir:** `cd 14-week/02-optional-activity` · `pip install -r requirements.txt` · `python optimizar_s14.py`
- `git add .` · `git commit -m "Entrega actividad opcional semana 14"` · `git push`
- Recuerda tener tu repo de perfil con el bloque CONFIG (`FULL_NAME` + `GITHUB_USER`).
- Actividad formativa y opcional (sin nota en Moodle).

## Referencias

[1] SQLite Consortium, "The SQLite Query Optimizer Overview." [Online]. Available: https://www.sqlite.org/optoverview.html

[2] SQLite Consortium, "EXPLAIN QUERY PLAN." [Online]. Available: https://www.sqlite.org/eqp.html

[3] SQLite Consortium, "Query Planning." [Online]. Available: https://www.sqlite.org/queryplanner.html

[4] M. Winand, *Use The Index, Luke: A guide to database performance for developers*. [Online]. Available: https://use-the-index-luke.com
