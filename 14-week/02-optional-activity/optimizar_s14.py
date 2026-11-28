"""Semana 14 · Opción A (SQL): optimizar una consulta lenta y demostrar la mejora con mediciones.

1. Construye (una sola vez) una base SQLite con el esquema de la Semana 6/10 y 630.720 lecturas sintéticas
   (12 sensores, una lectura cada 10 minutos durante 12 meses). La base queda en bd/ (no se sube a GitHub).
2. Ejecuta las variantes de consultas_s14.sql, mide cada una (mediana de 7 ejecuciones) y guarda el plan de ejecución.
3. Comprueba que TODAS las variantes devuelven exactamente las mismas lecturas: optimizar no puede cambiar el resultado.

Uso:  python optimizar_s14.py        (requiere Python 3.10+, pandas y numpy; SQLite viene con Python)
"""
import re
import sqlite3
import statistics
import time
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(__file__).parent
DATOS, SALIDA, BD = BASE / "datos", BASE / "salida", BASE / "bd" / "mantenimiento_s14.db"
SEMILLA = 2026
VECES = 7                                   # ejecuciones por variante (la 1.ª se descarta: calienta la caché)

DDL = """
CREATE TABLE linea_produccion (id_linea INTEGER PRIMARY KEY, nombre VARCHAR(80) NOT NULL UNIQUE, area VARCHAR(80) NOT NULL);
CREATE TABLE tipo_medicion (id_tipo_medicion INTEGER PRIMARY KEY, nombre VARCHAR(40) NOT NULL UNIQUE, unidad VARCHAR(15) NOT NULL);
CREATE TABLE equipo (id_equipo INTEGER PRIMARY KEY, id_linea INTEGER NOT NULL REFERENCES linea_produccion (id_linea),
    codigo VARCHAR(30) NOT NULL UNIQUE, tipo_equipo VARCHAR(40) NOT NULL, modelo VARCHAR(60), fecha_instalacion DATE NOT NULL);
CREATE TABLE sensor (id_sensor INTEGER PRIMARY KEY, id_equipo INTEGER NOT NULL REFERENCES equipo (id_equipo),
    id_tipo_medicion INTEGER NOT NULL REFERENCES tipo_medicion (id_tipo_medicion),
    codigo_iot VARCHAR(40) NOT NULL UNIQUE, fecha_instalacion DATE NOT NULL);
CREATE TABLE lectura_sensor (id_lectura INTEGER PRIMARY KEY, id_sensor INTEGER NOT NULL REFERENCES sensor (id_sensor),
    fecha_hora TEXT NOT NULL, valor NUMERIC(12, 4) NOT NULL, UNIQUE (id_sensor, fecha_hora));
CREATE INDEX idx_lectura_sensor_tiempo ON lectura_sensor (id_sensor, fecha_hora DESC);
CREATE INDEX idx_sensor_equipo ON sensor (id_equipo);
"""
BASE_TEMP = {1: 61.9, 2: 54.8, 3: 64.0, 4: 59.8, 5: 65.6, 6: 57.9}      # °C por equipo (el 3 es el COM-B-003, con deriva)
BASE_VIB = {1: 2.4, 2: 3.2, 3: 4.0, 4: 2.3, 5: 2.9, 6: 3.5}             # mm/s


# ------------------------------------------------------------------ 1. BASE DE DATOS
def construir_bd() -> None:
    if BD.exists():
        print(f"[BD] ya existe: {BD.name} ({BD.stat().st_size / 1e6:.0f} MB), se reutiliza")
        return
    BD.parent.mkdir(exist_ok=True)
    t0 = time.perf_counter()
    rng = np.random.default_rng(SEMILLA)
    ts = pd.date_range("2025-10-01 00:00", "2026-09-30 23:50", freq="10min")
    ts_txt = ts.strftime("%Y-%m-%d %H:%M:%S").tolist()
    n, avance, hora = len(ts), np.linspace(0, 1, len(ts)), ts.hour.to_numpy() + ts.minute.to_numpy() / 60
    con = sqlite3.connect(BD)
    con.executescript(DDL)
    con.executemany("INSERT INTO linea_produccion VALUES (?,?,?)", pd.read_csv(DATOS / "linea_produccion.csv").itertuples(index=False))
    con.executemany("INSERT INTO equipo VALUES (?,?,?,?,?,?)", pd.read_csv(DATOS / "equipo.csv").itertuples(index=False))
    con.executemany("INSERT INTO tipo_medicion VALUES (?,?,?)", [(1, "temperatura", "°C"), (2, "vibracion", "mm/s")])
    sensores = [(2 * e - 1 + k, e, 1 + k, f"IOT-{'TV'[k]}-{e:03d}", "2020-01-01") for e in range(1, 7) for k in (0, 1)]
    con.executemany("INSERT INTO sensor VALUES (?,?,?,?,?)", sensores)
    # Valores: ciclo diario + ruido; el equipo 3 (COM-B-003) se va calentando y vibrando más durante el año
    valores = {}
    for id_sensor, e, tipo, *_ in sensores:
        if tipo == 1:
            v = BASE_TEMP[e] + 1.5 * np.sin(2 * np.pi * hora / 24) + rng.normal(0, 0.8, n) + (10 * avance if e == 3 else 0)
        else:
            v = BASE_VIB[e] + rng.normal(0, 0.25, n) + (2.0 * avance if e == 3 else 0)
        valores[id_sensor] = np.round(v, 2)
    ids = [s[0] for s in sensores]
    filas = ((None, sid, ts_txt[i], float(valores[sid][i])) for i in range(n) for sid in ids)   # orden por tiempo, como llega de IoT
    con.executemany("INSERT INTO lectura_sensor VALUES (?,?,?,?)", filas)
    con.commit()
    con.execute("ANALYZE")                  # estadísticas para que el planificador elija con información
    con.commit()
    con.close()
    print(f"[BD] creada: {miles(n * len(ids))} lecturas · {BD.stat().st_size / 1e6:.0f} MB · {time.perf_counter() - t0:.1f} s")


# ------------------------------------------------------------------ 2. MEDIR
def miles(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def sin_comentarios(sql: str) -> str:
    """Quita las líneas de comentario (-- ...) para poder ejecutar el bloque tal cual."""
    return "\n".join(l for l in sql.splitlines() if not l.strip().startswith("--")).strip()


def leer_variantes() -> dict:
    texto = (BASE / "consultas_s14.sql").read_text(encoding="utf-8")
    partes = re.split(r"^-- ### (\w+)\s*$", texto, flags=re.M)
    return {partes[i]: partes[i + 1].strip() for i in range(1, len(partes), 2)}


def medir(con: sqlite3.Connection, sql: str) -> dict:
    tiempos = []
    for i in range(VECES):
        t0 = time.perf_counter()
        cur = con.execute(sql)
        filas = cur.fetchall()
        tiempos.append((time.perf_counter() - t0) * 1000)
    columnas = [d[0] for d in cur.description]
    plan = [r[3] for r in con.execute("EXPLAIN QUERY PLAN " + sql)]
    ms = tiempos[1:]                        # se descarta la primera ejecución
    return {"filas": filas, "columnas": columnas, "mediana": statistics.median(ms), "min": min(ms), "max": max(ms), "plan": plan}


def proyectar(r: dict) -> list:
    """Deja solo (fecha_hora, valor) para comparar variantes aunque traigan columnas distintas."""
    i, j = r["columnas"].index("fecha_hora"), r["columnas"].index("valor")
    return [(f[i], f[j]) for f in r["filas"]]


def main() -> None:
    SALIDA.mkdir(exist_ok=True)
    construir_bd()
    con = sqlite3.connect(BD)
    con.execute("DROP INDEX IF EXISTS idx_lectura_cubriente")      # estado de partida reproducible
    total = con.execute("SELECT COUNT(*) FROM lectura_sensor").fetchone()[0]
    sql = leer_variantes()
    print(f"[MEDIR] tabla lectura_sensor: {miles(total)} filas · {VECES} ejecuciones por variante (se descarta la 1.ª) · SQLite {sqlite3.sqlite_version}")

    res = {}
    for nombre in ["V0_original", "V1_solo_columnas", "V2_solo_rango", "V3_columnas_y_rango"]:
        res[nombre] = medir(con, sql[nombre])

    # Misma V3 sobre una copia SIN índices: muestra qué haría la consulta si no existiera ningún índice
    con.execute("DROP TABLE IF EXISTS lectura_sin_indices")
    con.execute("CREATE TABLE lectura_sin_indices AS SELECT id_lectura, id_sensor, fecha_hora, valor FROM lectura_sensor")
    res["V3_sin_indices"] = medir(con, sql["V3_columnas_y_rango"].replace("lectura_sensor", "lectura_sin_indices"))
    con.execute("DROP TABLE lectura_sin_indices")

    # Cambio 3: índice cubriente y la MISMA consulta V3
    t0 = time.perf_counter()
    con.execute(sin_comentarios(sql["Indice_cubriente"]))
    con.commit()
    assert con.execute("SELECT COUNT(*) FROM sqlite_master WHERE name = 'idx_lectura_cubriente'").fetchone()[0] == 1, "el índice no se creó"
    t_crear = time.perf_counter() - t0
    peso_mb = con.execute("SELECT SUM(pgsize) FROM dbstat WHERE name = 'idx_lectura_cubriente'").fetchone()[0] / 1e6
    res["V4_V3_con_indice_cubriente"] = medir(con, sql["V3_columnas_y_rango"])
    assert any("idx_lectura_cubriente" in p for p in res["V4_V3_con_indice_cubriente"]["plan"]), "el plan no usa el índice nuevo"

    # ------------------ 3. COMPROBAR que todas devuelven lo mismo
    ref = proyectar(res["V0_original"])
    for nombre, r in res.items():
        assert proyectar(r) == ref, f"{nombre} devuelve un resultado distinto"
    print(f"[COMPROBAR] las {len(res)} variantes devuelven las mismas {miles(len(ref))} lecturas (fecha_hora, valor)")

    # ------------------ Tabla de resultados
    base_ms = res["V0_original"]["mediana"]
    desc = {"V0_original": "Original: SELECT * + strftime() en el WHERE",
            "V1_solo_columnas": "Solo columnas necesarias (aún con strftime)",
            "V2_solo_rango": "Solo filtro por rango (aún con SELECT *)",
            "V3_columnas_y_rango": "Columnas necesarias + rango (índice que ya existía)",
            "V3_sin_indices": "La misma V3 sobre una copia sin índices",
            "V4_V3_con_indice_cubriente": "La misma V3 + índice cubriente nuevo"}
    filas_t = []
    for nombre, r in res.items():
        filas_t.append({"variante": nombre, "descripcion": desc[nombre], "filas": len(r["filas"]), "columnas": len(r["columnas"]),
                        "mediana_ms": round(r["mediana"], 1), "min_ms": round(r["min"], 1), "max_ms": round(r["max"], 1),
                        "veces_mas_rapida_que_V0": round(base_ms / r["mediana"], 1)})
    tabla = pd.DataFrame(filas_t)
    tabla.to_csv(SALIDA / "mediciones.csv", index=False)
    print("\n" + tabla.drop(columns="descripcion").to_string(index=False))
    print(f"\nÍndice cubriente: creado en {t_crear:.2f} s, ocupa {peso_mb:.0f} MB en disco y hay que actualizarlo en cada INSERT nuevo.")

    with open(SALIDA / "planes.txt", "w", encoding="utf-8") as f:
        for nombre, r in res.items():
            f.write(f"== {nombre} ==\n" + "\n".join("  " + p for p in r["plan"]) + "\n\n")
    print("[SALIDA] salida/mediciones.csv · salida/planes.txt")
    con.execute("DROP INDEX IF EXISTS idx_lectura_cubriente")
    con.commit()
    con.execute("VACUUM")                   # devuelve el archivo a su tamaño compacto: la base queda igual en cada corrida
    con.close()


if __name__ == "__main__":
    main()
