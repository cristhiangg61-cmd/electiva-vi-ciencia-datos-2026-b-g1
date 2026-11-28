"""Semana 12 · Rediseña un gráfico: del 'antes' (mal hecho) al 'después' (con principios).

Pregunta que debe responder el gráfico (la de la consulta Q1 de la Semana 10):
    ¿Qué equipo opera más caliente y cuánto se aleja del resto?

Genera en salida/:
    grafico_antes.png        el gráfico mal hecho (torta con adornos)
    grafico_despues.png      el rediseño
    comparacion_antes_despues.png   los dos lado a lado

Uso:  python grafico_s12.py        (requiere Python 3.10+, pandas, numpy y matplotlib)
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.image as mpimg
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE = Path(__file__).parent
DATOS, SALIDA = BASE / "datos", BASE / "salida"
UMBRAL = 70.0                      # °C, supuesto de ilustración del caso (Semana 10)
ROJO, GRIS = "#D62728", "#6B7280"


def coma(x: float, dec: int = 1) -> str:
    return f"{x:.{dec}f}".replace(".", ",")


def cargar() -> pd.DataFrame:
    """Temperatura promedio por equipo, con el número de lecturas en que se basa."""
    d = pd.read_csv(DATOS / "lecturas_listas_s10.csv", parse_dates=["fecha_hora"])
    t = d[d["tipo_medicion"] == "temperatura"]
    res = t.groupby("equipo")["valor"].agg(promedio="mean", n="count").reset_index()
    assert len(res) == 6 and res["n"].min() >= 26, "se esperaban 6 equipos con 26 o más lecturas"
    print(f"[CARGAR] {len(t)} lecturas de temperatura · {len(res)} equipos · "
          f"{t['fecha_hora'].min():%Y-%m-%d} a {t['fecha_hora'].max():%Y-%m-%d}")
    return res


def grafico_antes(res: pd.DataFrame) -> None:
    """Versión mal hecha a propósito: torta de temperaturas, colores arcoíris, sombra, sin título ni unidades."""
    colores = plt.cm.gist_rainbow(np.linspace(0, 1, len(res)))
    fig, ax = plt.subplots(figsize=(7, 5.2), dpi=150)
    ax.pie(res["promedio"], labels=res["equipo"], autopct="%1.1f%%", colors=colores,
           explode=[0.08] * len(res), shadow=True, startangle=40, textprops={"fontsize": 10})
    fig.tight_layout()
    fig.savefig(SALIDA / "grafico_antes.png")
    plt.close(fig)
    pct = 100 * res["promedio"] / res["promedio"].sum()
    top = res["promedio"].idxmax()
    print(f"[ANTES] torta: COM-B-003 aparece con {coma(pct[top])} % de... la suma de seis temperaturas (no significa nada)")


def grafico_despues(res: pd.DataFrame) -> dict:
    """Rediseño: barras horizontales ordenadas, eje desde 0, un solo color de alerta, umbral y título con conclusión."""
    r = res.sort_values("promedio", ascending=True).reset_index(drop=True)      # el mayor queda arriba
    top, segundo = r.iloc[-1], r.iloc[-2]
    brecha = top["promedio"] - segundo["promedio"]
    sobre = r[r["promedio"] >= UMBRAL]["equipo"].tolist()
    assert sobre == [top["equipo"]], "el mensaje del título supone que solo un equipo supera el umbral"

    fig, ax = plt.subplots(figsize=(8.6, 5), dpi=150)
    colores = [ROJO if e == top["equipo"] else GRIS for e in r["equipo"]]
    barras = ax.barh(r["equipo"], r["promedio"], color=colores, height=0.62)
    for b, v in zip(barras, r["promedio"]):                     # etiqueta dentro de la barra: no choca con la línea del umbral
        ax.text(v - 1.0, b.get_y() + b.get_height() / 2, f"{coma(v)} °C", va="center", ha="right",
                fontsize=10, fontweight="bold", color="white")
    ax.axvline(UMBRAL, color="#333333", lw=1.1, ls="--")
    ax.text(UMBRAL - 0.8, -0.78, f"Umbral {UMBRAL:.0f} °C\n(supuesto del caso)", ha="right", va="top", fontsize=8, color="#333333")
    ax.set_xlim(0, 95)
    ax.set_ylim(-1.35, len(r) - 0.45)
    ax.set_xlabel("Temperatura promedio (°C)")
    ax.set_title(f"Solo el compresor {top['equipo']} supera los {UMBRAL:.0f} °C:\npromedia {coma(top['promedio'])} °C, "
                 f"{coma(brecha, 1)} °C más que el siguiente equipo", loc="left", fontsize=12, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", alpha=0.2)
    fig.text(0.01, 0.01, f"Promedio de {r['n'].min()} a {r['n'].max()} lecturas por equipo, 21 a 30 de septiembre de 2026. Datos sintéticos del caso Siemens.",
             fontsize=7.5, color="#555555")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(SALIDA / "grafico_despues.png")
    plt.close(fig)
    print(f"[DESPUÉS] barras ordenadas · eje desde 0 · rojo solo para {top['equipo']} ({coma(top['promedio'], 2)} °C) · "
          f"brecha con el segundo ({segundo['equipo']}, {coma(segundo['promedio'], 2)} °C): {coma(brecha, 2)} °C")
    return {"top": top["equipo"], "brecha": brecha}


def comparacion() -> None:
    fig, axs = plt.subplots(1, 2, figsize=(15, 5.4), dpi=130, gridspec_kw={"width_ratios": [7, 8.6]})
    for ax, nombre, rotulo in zip(axs, ["grafico_antes.png", "grafico_despues.png"], ["ANTES", "DESPUÉS"]):
        ax.imshow(mpimg.imread(SALIDA / nombre))
        ax.set_title(rotulo, fontsize=13, fontweight="bold", color=ROJO if rotulo == "ANTES" else "#1B7F3B")
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(SALIDA / "comparacion_antes_despues.png")
    plt.close(fig)
    print("[SALIDA] salida/grafico_antes.png · salida/grafico_despues.png · salida/comparacion_antes_despues.png")


def main() -> None:
    SALIDA.mkdir(exist_ok=True)
    res = cargar()
    grafico_antes(res)
    grafico_despues(res)
    comparacion()


if __name__ == "__main__":
    main()
