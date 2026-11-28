"""Semana 11 · Análisis de una serie de tiempo: agregación mensual y media móvil.

  1. CARGAR    la serie diaria con la fecha como índice (DatetimeIndex).
  2. AGREGAR   por mes con resample("MS").
  3. SUAVIZAR  con una media móvil de 3 meses (rolling).
  4. INTERPRETAR  tendencia (pendiente de una recta) y estacionalidad (promedio por mes del año).
  5. GRAFICAR  la serie con su media móvil y comprobar el método con las lecturas reales de 10 días.

Uso:  python serie_temporal_s11.py        (requiere Python 3.10+, pandas, numpy y matplotlib)
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")                      # sin ventana: guarda el PNG directamente
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE = Path(__file__).parent
DATOS, SALIDA = BASE / "datos", BASE / "salida"
VENTANA = 3                                # meses de la media móvil
UMBRAL = 70.0                              # °C, supuesto de ilustración del caso (Semana 10)
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
MESES_LARGO = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre",
               "octubre", "noviembre", "diciembre"]


# ---------------------------------------------------------------- 1. CARGAR
def cargar() -> pd.Series:
    df = pd.read_csv(DATOS / "serie_diaria_com_b_003.csv", parse_dates=["fecha"])
    serie = df.set_index("fecha")["temperatura_c"].sort_index()
    assert serie.index.is_unique and serie.notna().all(), "la serie debe tener fechas únicas y sin vacíos"
    assert (serie.index.to_series().diff().dropna() == pd.Timedelta(days=1)).all(), "faltan días en la serie"
    print(f"[1/5 CARGAR] {len(serie)} días · {serie.index.min():%Y-%m-%d} a {serie.index.max():%Y-%m-%d} · "
          f"índice {type(serie.index).__name__} · temperatura {serie.min():.1f}-{serie.max():.1f} °C")
    return serie


# ---------------------------------------------------------------- 2-3. AGREGAR Y SUAVIZAR
def agregar(serie: pd.Series) -> pd.DataFrame:
    mensual = serie.resample("MS").mean().round(2).to_frame("temp_media")         # MS = inicio de mes
    mensual["dias"] = serie.resample("MS").count()
    mensual["media_movil_3m"] = mensual["temp_media"].rolling(VENTANA).mean().round(2)
    assert (mensual["dias"] >= 28).all(), "algún mes está incompleto"
    print(f"[2/5 AGREGAR] resample('MS').mean(): {len(serie)} días -> {len(mensual)} meses (28 a 31 días cada uno)")
    print(f"[3/5 SUAVIZAR] rolling({VENTANA}).mean(): los primeros {VENTANA - 1} meses quedan sin valor (ventana incompleta)")
    return mensual


# ---------------------------------------------------------------- 4. INTERPRETAR
def interpretar(mensual: pd.DataFrame) -> dict:
    y = mensual["temp_media"].to_numpy()
    t = np.arange(len(y))
    pendiente, intercepto = np.polyfit(t, y, 1)
    residuo = y - (intercepto + pendiente * t)                       # lo que queda al quitar la tendencia
    por_mes = pd.Series(residuo, index=mensual.index.month).groupby(level=0).mean().round(2)
    primero, ultimo = y[:12].mean(), y[-12:].mean()
    cruce = mensual.index[mensual["media_movil_3m"] >= UMBRAL]
    calientes = por_mes[por_mes > 0].index                           # meses por encima de la tendencia
    res = {"pendiente": pendiente, "intercepto": intercepto, "primero": primero, "ultimo": ultimo,
           "por_mes": por_mes, "pico": por_mes.idxmax(), "valle": por_mes.idxmin(),
           "amplitud": por_mes.max() - por_mes.min(), "calientes": (calientes.min(), calientes.max()), "anual_mes": (ultimo - primero) / 12, "cruce": cruce[0] if len(cruce) else None}
    print(f"[4/5 INTERPRETAR]")
    print(f"    tendencia: {pendiente:+.3f} °C por mes ({pendiente * 12:+.2f} °C por año) · "
          f"promedio año 1 {primero:.2f} °C -> año 2 {ultimo:.2f} °C ({ultimo - primero:+.2f} °C)")
    print(f"    estacionalidad (desviación media respecto a la tendencia, °C): " +
          " ".join(f"{MESES[m - 1]} {v:+.2f}" for m, v in por_mes.items()))
    print(f"    comparación año contra año (mismos meses, sin efecto de la época): {ultimo - primero:+.2f} °C ≈ {(ultimo - primero) / 12:+.2f} °C por mes")
    print(f"    mes más caliente del año: {MESES[res['pico'] - 1]} · más frío: {MESES[res['valle'] - 1]} · "
          f"diferencia pico-valle: {res['amplitud']:.2f} °C")
    if res["cruce"] is not None:
        print(f"    la media móvil de 3 meses llega a {UMBRAL:.0f} °C por primera vez en {MESES[res['cruce'].month - 1]} {res['cruce'].year}")
    else:
        print(f"    la media móvil de 3 meses nunca llega a {UMBRAL:.0f} °C")
    return res


# ---------------------------------------------------------------- 5. GRAFICAR
def _eje_meses(ax) -> None:
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: (lambda d: f"{MESES[d.month - 1]} {d.year}")(mdates.num2date(x))))
    plt.setp(ax.get_xticklabels(), rotation=0, ha="center", fontsize=8)


def graficar(serie: pd.Series, mensual: pd.DataFrame, r: dict) -> None:
    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=150)
    ax.plot(serie.index, serie, color="#BBBBBB", lw=0.6, label="Dato diario")
    ax.plot(mensual.index, mensual["temp_media"], color="#1F77B4", lw=1.2, marker="o", ms=3.5, label="Promedio mensual")
    ax.plot(mensual.index, mensual["media_movil_3m"], color="#D62728", lw=2.6, label=f"Media móvil de {VENTANA} meses")
    t = np.arange(len(mensual))
    ax.plot(mensual.index, r["intercepto"] + r["pendiente"] * t, color="#333333", lw=1.2, ls="--",
            label=f"Tendencia lineal ({r['pendiente']:+.2f} °C/mes)".replace(".", ","))
    ax.axhline(UMBRAL, color="#8C564B", lw=1, ls=":")
    ax.text(serie.index[2], UMBRAL + 0.25, f"Umbral de {UMBRAL:.0f} °C (supuesto del caso)", fontsize=8, color="#8C564B")
    m1, m2 = r["calientes"]
    lo, hi = sorted([r["pendiente"], r["anual_mes"]])
    ax.set_title(f"El compresor COM-B-003 se calienta entre {str(round(lo, 1)).replace(".", ",")} y {str(round(hi, 1)).replace(".", ",")} °C por mes\ny es más caliente de {MESES_LARGO[m1 - 1]} a {MESES_LARGO[m2 - 1]}",
                 fontsize=11.5, loc="left", fontweight="bold")
    ax.set_ylabel("Temperatura (°C)")
    ax.set_xlabel("Mes (serie sintética: 1 oct 2024 – 30 sep 2026)")
    _eje_meses(ax)
    ax.grid(axis="y", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="upper left", fontsize=8, frameon=False, ncol=2, bbox_to_anchor=(0, 0.93))
    fig.tight_layout()
    fig.savefig(SALIDA / "grafico_serie_mensual.png")
    plt.close(fig)
    print(f"[5/5 GRAFICAR] salida/grafico_serie_mensual.png")


# ---------------------------------------------------------------- COMPROBACIÓN CON LOS DATOS REALES
def comprobar_con_datos_reales() -> None:
    real = pd.read_csv(DATOS / "lecturas_listas_s10.csv", parse_dates=["fecha_hora"])
    real = real[(real["equipo"] == "COM-B-003") & (real["tipo_medicion"] == "temperatura")].set_index("fecha_hora")["valor"].sort_index()
    mes = real.resample("MS").mean()
    dia = real.resample("D").mean().round(2).to_frame("temp_media")
    dia["media_movil_3d"] = dia["temp_media"].rolling(3).mean().round(2)
    print("\n--- Comprobación con las lecturas reales del caso (COM-B-003, Semanas 9-10) ---")
    print(f"{len(real)} lecturas entre {real.index.min():%Y-%m-%d} y {real.index.max():%Y-%m-%d}: "
          f"resample('MS') da {len(mes)} fila(s) -> no alcanza para tendencia mensual; resample('D') da {len(dia)} días.")
    pend = np.polyfit(np.arange(len(dia)), dia["temp_media"], 1)[0]
    print(f"promedio diario: {dia['temp_media'].iloc[0]:.2f} °C el 21-sep -> {dia['temp_media'].iloc[-1]:.2f} °C el 30-sep · "
          f"pendiente {pend:+.2f} °C por día")
    fig, ax = plt.subplots(figsize=(8, 4), dpi=150)
    ax.plot(dia.index, dia["temp_media"], color="#1F77B4", marker="o", lw=1.2, label="Promedio diario")
    ax.plot(dia.index, dia["media_movil_3d"], color="#D62728", lw=2.4, label="Media móvil de 3 días")
    ax.set_title(f"Datos reales: el COM-B-003 subió {str(round(pend, 1)).replace('.', ',')} °C por día en 10 días", fontsize=11, loc="left", fontweight="bold")
    ax.set_ylabel("Temperatura (°C)")
    ax.set_xlabel("Día (septiembre de 2026)")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d"))
    ax.xaxis.set_major_locator(mdates.DayLocator(interval=1))
    ax.grid(axis="y", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(SALIDA / "grafico_datos_reales_10_dias.png")
    plt.close(fig)
    print("salida/grafico_datos_reales_10_dias.png")


def main() -> None:
    SALIDA.mkdir(exist_ok=True)
    serie = cargar()
    mensual = agregar(serie)
    r = interpretar(mensual)
    graficar(serie, mensual, r)
    mensual.reset_index().rename(columns={"fecha": "mes"}).to_csv(SALIDA / "serie_mensual.csv", index=False)
    print("    salida/serie_mensual.csv")
    comprobar_con_datos_reales()


if __name__ == "__main__":
    main()
