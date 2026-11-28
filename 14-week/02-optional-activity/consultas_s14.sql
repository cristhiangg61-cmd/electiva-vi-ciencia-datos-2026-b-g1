-- Semana 14 · Opción A (SQL): optimizar una consulta lenta.
-- Pregunta: ¿cuál fue la serie de temperatura del compresor COM-B-003 en septiembre de 2026?
--           (es la serie que alimenta el gráfico del KPI 2 del tablero de la Semana 13)
-- Tabla: lectura_sensor, 630.720 filas (12 sensores, una lectura cada 10 minutos, oct 2025 a sep 2026).
-- Cada bloque "-- ###" es una variante; el script las ejecuta, las mide y comprueba que devuelven lo mismo.

-- ### V0_original
-- ANTES: SELECT * + función sobre la columna en el WHERE.
SELECT *
FROM   lectura_sensor AS l
JOIN   sensor         AS s ON s.id_sensor = l.id_sensor
JOIN   equipo         AS e ON e.id_equipo = s.id_equipo
JOIN   tipo_medicion  AS t ON t.id_tipo_medicion = s.id_tipo_medicion
WHERE  e.codigo = 'COM-B-003'
  AND  t.nombre = 'temperatura'
  AND  strftime('%Y-%m', l.fecha_hora) = '2026-09'
ORDER  BY l.fecha_hora;

-- ### V1_solo_columnas
-- Cambio 1 aislado: pedir solo las columnas necesarias.
SELECT l.fecha_hora, l.valor
FROM   lectura_sensor AS l
JOIN   sensor         AS s ON s.id_sensor = l.id_sensor
JOIN   equipo         AS e ON e.id_equipo = s.id_equipo
JOIN   tipo_medicion  AS t ON t.id_tipo_medicion = s.id_tipo_medicion
WHERE  e.codigo = 'COM-B-003'
  AND  t.nombre = 'temperatura'
  AND  strftime('%Y-%m', l.fecha_hora) = '2026-09'
ORDER  BY l.fecha_hora;

-- ### V2_solo_rango
-- Cambio 2 aislado: filtro por rango (sin función sobre la columna), pero todavía con SELECT *.
SELECT *
FROM   lectura_sensor AS l
JOIN   sensor         AS s ON s.id_sensor = l.id_sensor
JOIN   equipo         AS e ON e.id_equipo = s.id_equipo
JOIN   tipo_medicion  AS t ON t.id_tipo_medicion = s.id_tipo_medicion
WHERE  e.codigo = 'COM-B-003'
  AND  t.nombre = 'temperatura'
  AND  l.fecha_hora >= '2026-09-01' AND l.fecha_hora < '2026-10-01'
ORDER  BY l.fecha_hora;

-- ### V3_columnas_y_rango
-- DESPUÉS: columnas necesarias + filtro por rango (usa el índice (id_sensor, fecha_hora) que ya existe).
SELECT l.fecha_hora, l.valor
FROM   lectura_sensor AS l
JOIN   sensor         AS s ON s.id_sensor = l.id_sensor
JOIN   equipo         AS e ON e.id_equipo = s.id_equipo
JOIN   tipo_medicion  AS t ON t.id_tipo_medicion = s.id_tipo_medicion
WHERE  e.codigo = 'COM-B-003'
  AND  t.nombre = 'temperatura'
  AND  l.fecha_hora >= '2026-09-01' AND l.fecha_hora < '2026-10-01'
ORDER  BY l.fecha_hora;

-- ### Indice_cubriente
-- Cambio 3: índice que contiene todo lo que la consulta lee (no hace falta ir a la tabla).
-- La consulta es la V3 sin ningún cambio; solo se crea este índice antes de medirla otra vez.
CREATE INDEX idx_lectura_cubriente ON lectura_sensor (id_sensor, fecha_hora, valor);
