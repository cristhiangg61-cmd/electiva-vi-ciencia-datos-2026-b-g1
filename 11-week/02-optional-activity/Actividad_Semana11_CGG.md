# Actividad Práctica — Semana 11
## Análisis de una serie de tiempo

**Estudiante:** Cristhian Gaitán Guzmán
**Programa:** Facultad de Ingeniería, Corporación Universitaria del Huila (CORHUILA)
**Asignatura:** Ciencia de Datos (Cód. 69109) · Pénsum 40D · Grupo 1
**Docente:** Jesús Ariel Gonzáles Bonilla
**Unidad / Corte:** Unidad 3 — Análisis temporal, visualización y optimización · Semana 11 · Corte 3
**Tipo:** Formativa, opcional, sin nota en Moodle · individual · periodo 2026-B
**Fecha:** Noviembre de 2026

---

## 1. Caso y alcance

Seguimos con el mantenimiento predictivo en una planta de Siemens (Semanas 1 a 10). La serie analizada es la **temperatura diaria del compresor `COM-B-003`**, el equipo que las Semanas 9 y 10 mostraron como el más caliente y el de mayor riesgo.

> **Nota importante sobre los datos.** Las lecturas reales del caso cubren solo **10 días** (21 al 30 de septiembre de 2026), y agregar por mes necesita varios meses de historia: con esos datos `resample("MS")` devuelve **una sola fila**. Por eso la serie principal es **sintética**: 730 días (1 oct 2024 – 30 sep 2026) generados con `generar_datos.py`, con semilla fija y reglas declaradas (nivel inicial 64,5 °C, desgaste de +0,0075 °C por día, estacionalidad anual de ±2 °C y ruido normal de 1,5 °C). **Esos parámetros son supuestos de ilustración, no mediciones.** Los 10 días reales se usan aparte, como comprobación del método (§6).

| Punto de la guía | Pts | Dónde se resuelve |
|---|---|---|
| Carga y agregación temporal | 40 | §2 (carga con fecha como índice) y §3 (`resample` mensual) · `serie_temporal_s11.py` |
| Media móvil + gráfico | 35 | §4 · `salida/grafico_serie_mensual.png` |
| Interpretación (tendencia / estacionalidad) | 25 | §5 |

## 2. Carga: la fecha como índice

```python
df = pd.read_csv("datos/serie_diaria_com_b_003.csv", parse_dates=["fecha"])
serie = df.set_index("fecha")["temperatura_c"].sort_index()
```

`parse_dates` convierte el texto en fechas reales y `set_index` las deja como `DatetimeIndex`, que es lo que permite agregar por periodos. El script comprueba con `assert` que las fechas son únicas, que no hay vacíos y que no falta ningún día.

| Dato | Valor |
|---|---|
| Días | 730 (24 meses completos) |
| Rango | 2024-10-01 a 2026-09-30 |
| Temperatura diaria | mínimo 59,4 °C · máximo 74,8 °C |

## 3. Agregación mensual

```python
mensual = serie.resample("MS").mean().round(2).to_frame("temp_media")   # MS = inicio de mes
```

730 días pasan a **24 meses**, de 28 a 31 días cada uno (el `assert dias >= 28` descarta meses incompletos). Se usa la **media** y no la suma porque la temperatura es una magnitud que se promedia; sumarla no tendría sentido físico. La tabla completa está en `salida/serie_mensual.csv`.

| Mes | Temp. media (°C) | Media móvil 3 m (°C) | | Mes | Temp. media (°C) | Media móvil 3 m (°C) |
|---|---:|---:|---|---|---:|---:|
| oct 2024 | 65,10 | — | | oct 2025 | 67,91 | 68,34 |
| nov 2024 | 65,07 | — | | nov 2025 | 67,33 | 67,97 |
| dic 2024 | 63,44 | 64,54 | | dic 2025 | 66,38 | 67,21 |
| ene 2025 | 63,32 | 63,94 | | ene 2026 | 66,09 | 66,60 |
| feb 2025 | 63,75 | 63,50 | | feb 2026 | 66,33 | 66,27 |
| mar 2025 | 64,65 | 63,91 | | mar 2026 | 67,27 | 66,56 |
| abr 2025 | 65,42 | 64,61 | | abr 2026 | 68,06 | 67,22 |
| may 2025 | 66,79 | 65,62 | | may 2026 | 69,37 | 68,23 |
| jun 2025 | 67,49 | 66,57 | | jun 2026 | 70,67 | 69,37 |
| jul 2025 | 69,04 | 67,77 | | jul 2026 | 70,79 | 70,28 |
| ago 2025 | 68,45 | 68,33 | | ago 2026 | 71,71 | 71,06 |
| sep 2025 | 68,66 | 68,72 | | sep 2026 | 71,42 | 71,31 |

## 4. Media móvil y gráfico

```python
mensual["media_movil_3m"] = mensual["temp_media"].rolling(3).mean().round(2)
```

Cada valor es el promedio del mes y los dos anteriores, así que **los primeros 2 meses quedan sin valor** (la ventana está incompleta). Se eligieron 3 meses porque suaviza el ruido de un mes a otro sin borrar la forma estacional; con 12 meses la estacionalidad desaparecería por completo y solo quedaría la tendencia.

![Serie mensual con media móvil](salida/grafico_serie_mensual.png)

**Decisiones de diseño** (las de la Semana 12): gráfico de líneas porque es una serie en el tiempo; el dato diario va en gris claro como contexto y la media móvil en rojo grueso como protagonista; el título dice la conclusión y no solo el nombre de la variable; ejes con unidades; se marca el umbral de 70 °C del caso como referencia.

## 5. Interpretación: tendencia y estacionalidad

**Tendencia: ascendente.** El promedio mensual pasa de 65,93 °C (oct 2024 – sep 2025) a 68,61 °C (oct 2025 – sep 2026): **+2,68 °C en un año, unos 0,22 °C por mes**. La recta ajustada a los 24 promedios da 0,29 °C por mes; es algo mayor porque con solo dos ciclos la estacionalidad contamina el ajuste, así que la comparación año contra año (mismos meses) es la medida más confiable. La media móvil de 3 meses llega a 70 °C por primera vez en **julio de 2026**.

**Estacionalidad: sí hay, y se repite.** Una vez quitada la tendencia, el compresor está por encima de lo esperado de **mayo a noviembre** (máximo hacia julio, +1,63 °C) y por debajo de **diciembre a abril** (mínimo en enero, −1,84 °C). La diferencia entre el mes más caliente y el más frío es de **3,5 °C**, casi tanto como lo que sube la tendencia en un año.

**Qué significa para el caso.** Las dos cosas se suman: un mes de julio sin intervención ya está cerca de los 71 °C, mientras que la misma tendencia en enero se vería más baja. Comparar un mes con el anterior confunde ambos efectos; conviene comparar contra el **mismo mes del año anterior**.

**Cuidado al leerlo.** La tendencia y la estacionalidad **están en la serie porque se programaron en el generador**; con datos reales no esperaría una separación tan limpia, y con solo 24 meses el patrón estacional se apoya en apenas dos observaciones por mes.

## 6. Comprobación con los datos reales (10 días)

```python
real.resample("MS").mean()   # 1 fila  -> no alcanza para tendencia mensual
real.resample("D").mean()    # 10 filas -> sí alcanza a nivel diario
```

Con las 29 lecturas de temperatura del `COM-B-003` de las Semanas 9-10, el mismo método a escala diaria (media móvil de 3 días) muestra una subida de **74,79 °C el 21 de septiembre a 83,59 °C el 30**, unos **+1,0 °C por día**.

![Datos reales, 10 días](salida/grafico_datos_reales_10_dias.png)

**Estas dos series no deben unirse.** La real sube 1 °C por día porque el generador de la Semana 9 programó una deriva rápida en ese compresor; la sintética sube 0,0075 °C por día. Sus niveles tampoco coinciden (la real promedia 78,5 °C en septiembre y la sintética 71,4 °C). Son dos ejemplos del mismo método con escalas de tiempo distintas, no una sola historia.

## 7. Qué se verificó (y qué no)

| Verificación | Resultado |
|---|---|
| `python generar_datos.py` y `python serie_temporal_s11.py` ejecutados dos veces | Salida idéntica (misma suma MD5 de la serie diaria y de la mensual); coincide con `salida_esperada.txt` |
| Serie sin vacíos ni días faltantes | Comprobado con `assert` |
| Meses completos (28 a 31 días) | Comprobado con `assert` |
| Gráficos | Revisados visualmente después de generarlos |
| **No verificado** | Que el desgaste de 0,0075 °C/día, la estacionalidad de ±2 °C y el umbral de 70 °C correspondan a un compresor real; que el método aguante datos reales con huecos o cambios de sensor |

Probado con Python 3.12.3, pandas 3.0.2, numpy 2.4.4 y matplotlib 3.10.8.

## Conclusión

Agregar por mes (`resample`) y suavizar con una media móvil (`rolling`) convierte 730 lecturas ruidosas en una historia legible: el compresor `COM-B-003` se calienta de forma sostenida (≈ 0,22 °C por mes) y además tiene una época del año más caliente (mayo a noviembre). La lección práctica es separar las dos cosas antes de decidir: lo que sube por desgaste pide mantenimiento; lo que sube por la época se espera y se vigila. También quedó claro un límite del método: **10 días de datos reales no alcanzan para hablar de meses**, y la serie larga usada aquí es una ilustración construida, no una medición.

## Entrega

- **Carpeta:** `11-week/02-optional-activity/`
- **Archivos:** este documento, `generar_datos.py`, `serie_temporal_s11.py`, `requirements.txt`, `salida_esperada.txt`, `datos/` (serie diaria sintética y lecturas reales de la Semana 10) y `salida/` (serie mensual y 2 gráficos).
- **Cómo reproducir:** `cd 11-week/02-optional-activity` · `pip install -r requirements.txt` · `python generar_datos.py` · `python serie_temporal_s11.py`
- `git add .` · `git commit -m "Entrega actividad opcional semana 11"` · `git push`
- Recuerda tener tu repo de perfil con el bloque CONFIG (`FULL_NAME` + `GITHUB_USER`).
- Actividad formativa y opcional (sin nota en Moodle).

## Referencias

[1] W. McKinney, "Data structures for statistical computing in Python," in *Proc. 9th Python in Science Conf. (SciPy 2010)*, 2010, pp. 56–61.

[2] pandas development team, "Time series / date functionality," *pandas User Guide*. [Online]. Available: https://pandas.pydata.org/docs/user_guide/timeseries.html

[3] pandas development team, "Windowing operations," *pandas User Guide*. [Online]. Available: https://pandas.pydata.org/docs/user_guide/window.html

[4] R. J. Hyndman and G. Athanasopoulos, *Forecasting: Principles and Practice*, 3rd ed. Melbourne, Australia: OTexts, 2021. [Online]. Available: https://otexts.com/fpp3/

[5] J. D. Hunter, "Matplotlib: A 2D graphics environment," *Comput. Sci. Eng.*, vol. 9, no. 3, pp. 90–95, 2007.
