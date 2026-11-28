"""Semana 13 · Diseña un dashboard: 3 KPIs con objetivo, boceto y filtros.

Proceso elegido: mantenimiento predictivo de la planta de Siemens (el caso de las Semanas 1 a 12).
Los valores del boceto salen de los datos del caso (Semanas 7 y 10), para que el tablero
no sea un dibujo vacío; siguen siendo datos sintéticos e ilustrativos.

Genera en salida/:
    kpis.csv               definición, meta y valor actual de cada KPI
    boceto_dashboard.png   el boceto del tablero

Uso:  python dashboard_s13.py        (requiere Python 3.10+, pandas, numpy y matplotlib)
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch

BASE = Path(__file__).parent
DATOS, SALIDA = BASE / "datos", BASE / "salida"

# Umbrales: TODOS son supuestos de ilustración del caso (los dos primeros ya se usaron en la Semana 10)
UMBRAL_TEMP = 70.0        # °C
RIESGO_ALTO, RIESGO_MEDIO = 0.70, 0.40
UMBRAL_VIB = 4.5          # mm/s  (supuesto nuevo de esta semana)
META_PCT_TEMP = 5.0       # % de lecturas de temperatura permitido sobre el umbral

ROJO, GRIS, GRIS_CLARO, AZUL_OSC = "#D62728", "#6B7280", "#C9CDD3", "#1F2937"


def coma(x: float, dec: int = 1) -> str:
    return f"{x:.{dec}f}".replace(".", ",")


# ------------------------------------------------------------------ DATOS Y KPIs
def cargar() -> dict:
    lect = pd.read_csv(DATOS / "lecturas_listas_s10.csv", parse_dates=["fecha_hora"])
    eq = pd.read_csv(DATOS / "equipo.csv")[["id_equipo", "codigo"]]
    pred = pd.read_csv(DATOS / "prediccion_riesgo.csv", parse_dates=["fecha_calculo"])
    temp = lect[lect["tipo_medicion"] == "temperatura"]
    vib = lect[lect["tipo_medicion"] == "vibracion"]

    pred = pred.merge(eq, on="id_equipo").sort_values(["codigo", "fecha_calculo"])
    ultima = pred.groupby("codigo").tail(1).set_index("codigo")["probabilidad_falla"]     # KPI 1
    previa = pred.groupby("codigo").head(1).set_index("codigo")["probabilidad_falla"]
    n_sobre = int((temp["valor"] >= UMBRAL_TEMP).sum())                                   # KPI 2
    vib_prom = vib.groupby("equipo")["valor"].mean()                                      # KPI 3
    temp_dia = temp.assign(dia=temp["fecha_hora"].dt.normalize()).groupby(["dia", "equipo"])["valor"].mean().unstack()

    d = {"temp_dia": temp_dia, "vib_prom": vib_prom, "ultima": ultima, "previa": previa,
         "n_riesgo_alto": int((ultima >= RIESGO_ALTO).sum()), "n_equipos": len(ultima),
         "pct_temp": 100 * n_sobre / len(temp), "n_sobre": n_sobre, "n_temp": len(temp),
         "n_vib_alta": int((vib_prom >= UMBRAL_VIB).sum()),
         "dia_ini": lect["fecha_hora"].min(), "dia_fin": lect["fecha_hora"].max()}
    # Comprobaciones de las que dependen los títulos del boceto
    assert d["n_equipos"] == 6 and set(ultima.index) == set(vib_prom.index) == set(temp_dia.columns)
    alto = ultima[ultima >= RIESGO_ALTO].index.tolist()
    assert sorted(alto) == ["COM-B-003", "MEZ-C-006"] and all(ultima[e] - previa[e] > 0.2 for e in alto), "título del riesgo"
    assert (temp_dia.drop(columns="COM-B-003").max() < UMBRAL_TEMP).all(), "título de temperatura"
    assert vib_prom[vib_prom >= UMBRAL_VIB].index.tolist() == ["COM-B-003"], "título de vibración"
    print(f"[CARGAR] {len(lect)} lecturas ({d['dia_ini']:%Y-%m-%d} a {d['dia_fin']:%Y-%m-%d}) · {d['n_equipos']} equipos · 2 fechas de predicción")
    return d


def tabla_kpis(d: dict) -> pd.DataFrame:
    k = pd.DataFrame([
        ["KPI 1", "Equipos con riesgo Alto",
         f"Cantidad de equipos cuya última probabilidad de falla es >= {coma(RIESGO_ALTO, 2)}",
         "0 equipos", f"{d['n_riesgo_alto']} de {d['n_equipos']}", d["n_riesgo_alto"] == 0, "prediccion_riesgo (Semana 7)"],
        ["KPI 2", "% de lecturas de temperatura sobre el umbral",
         f"100 x lecturas de temperatura >= {UMBRAL_TEMP:.0f} °C / total de lecturas de temperatura",
         f"<= {META_PCT_TEMP:.0f} %", f"{coma(d['pct_temp'])} % ({d['n_sobre']} de {d['n_temp']})", d["pct_temp"] <= META_PCT_TEMP, "lecturas_listas (Semana 10)"],
        ["KPI 3", "Equipos con vibración sobre el umbral",
         f"Cantidad de equipos con vibración promedio >= {coma(UMBRAL_VIB)} mm/s",
         "0 equipos", f"{d['n_vib_alta']} de {d['n_equipos']}", d["n_vib_alta"] == 0, "lecturas_listas (Semana 10)"],
    ], columns=["kpi", "nombre", "formula", "meta", "valor_actual", "cumple_meta", "fuente"])
    k.to_csv(SALIDA / "kpis.csv", index=False)
    for _, r in k.iterrows():
        print(f"[{r['kpi']}] {r['nombre']}: {r['valor_actual']} · meta {r['meta']} · {'CUMPLE' if r['cumple_meta'] else 'NO CUMPLE'}")
    return k


# ------------------------------------------------------------------ BOCETO
def panel(bg, x, y, w, h, borde="#D5D8DD", lw=1.0):
    bg.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.008", fc="white", ec=borde, lw=lw))


def estilo_eje(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=8, length=2)
    ax.grid(axis="x", alpha=0.18)


def boceto(d: dict, k: pd.DataFrame) -> None:
    fig = plt.figure(figsize=(14, 8.6), dpi=130, facecolor="#F3F4F6")
    bg = fig.add_axes([0, 0, 1, 1]); bg.set_xlim(0, 1); bg.set_ylim(0, 1); bg.axis("off")

    # Encabezado y filtros
    bg.text(0.02, 0.965, "Mantenimiento predictivo · Planta Siemens (caso ilustrativo)", fontsize=14, fontweight="bold", color=AZUL_OSC, va="center")
    bg.text(0.98, 0.965, f"Datos al {d['dia_fin']:%d/%m/%Y} · BOCETO", fontsize=9, color=GRIS, ha="right", va="center")
    filtros = [("Fecha", f"{d['dia_ini']:%d} – {d['dia_fin']:%d} sep 2026"), ("Línea", "Todas (A, B, C)"),
               ("Equipo", "Todos (6)"), ("Tipo de equipo", "Todos")]
    x = 0.02
    for nombre, valor in filtros:
        panel(bg, x, 0.875, 0.2, 0.05)
        bg.text(x + 0.01, 0.9, f"{nombre}:", fontsize=8.5, color=GRIS, va="center")
        bg.text(x + 0.018 + 0.0062 * len(nombre), 0.9, f"{valor}  ▾", fontsize=8.5, color=AZUL_OSC, va="center", fontweight="bold")
        x += 0.2125
    bg.text(0.87, 0.9, "Los filtros afectan a\ntodo el tablero.", fontsize=7.5, color=GRIS, va="center", linespacing=1.2)

    # Tarjetas KPI (orden de lectura: de izquierda a derecha)
    for i, (_, r) in enumerate(k.iterrows()):
        x0 = 0.02 + i * 0.3267
        cumple = bool(r["cumple_meta"])
        color = "#2E8B57" if cumple else ROJO
        panel(bg, x0, 0.69, 0.3133, 0.155, borde=color, lw=1.6)
        bg.add_patch(plt.Rectangle((x0, 0.835), 0.3133, 0.01, fc=color, ec="none"))
        bg.text(x0 + 0.012, 0.815, f"{r['kpi']} · {r['nombre']}", fontsize=9.5, fontweight="bold", color=AZUL_OSC, va="center")
        valor, _, resto = r["valor_actual"].partition(" (")
        bg.text(x0 + 0.012, 0.76, valor, fontsize=26, fontweight="bold", color=color, va="center")
        bg.text(x0 + 0.012, 0.715, f"Meta: {r['meta']}" + (f"   ({resto[:-1]})" if resto else ""), fontsize=8.5, color=GRIS, va="center")
        bg.text(x0 + 0.3133 - 0.012, 0.76, "● " + ("Cumple" if cumple else "No cumple"), fontsize=9, fontweight="bold", color=color, ha="right", va="center")

    # --- Gráfico 1 (grande, izquierda): riesgo por equipo -> KPI 1
    panel(bg, 0.02, 0.04, 0.4467, 0.62)
    ax1 = fig.add_axes([0.095, 0.085, 0.355, 0.44])
    r = d["ultima"].sort_values(); prev = d["previa"][r.index]
    col = [ROJO if v >= RIESGO_ALTO else (GRIS if v >= RIESGO_MEDIO else GRIS_CLARO) for v in r]
    ax1.barh(r.index, r.values, color=col, height=0.6)
    ax1.scatter(prev.values, r.index, s=38, facecolor="white", edgecolor=AZUL_OSC, zorder=3, label="Predicción del 15 sep")
    for yy, v in enumerate(r.values):
        ax1.text(v + 0.015, yy, coma(v, 2), fontsize=9, fontweight="bold", color=ROJO if v >= RIESGO_ALTO else AZUL_OSC, va="center")
    for u, t in [(RIESGO_MEDIO, "Medio ≥ 0,40"), (RIESGO_ALTO, "Alto ≥ 0,70")]:
        ax1.axvline(u, color=AZUL_OSC, lw=0.9, ls="--"); ax1.text(u, len(r) - 0.35, t, fontsize=7.5, ha="center", color=AZUL_OSC)
    ax1.set_xlim(0, 1.05); ax1.set_ylim(-0.6, len(r) - 0.1)
    ax1.set_xlabel("Probabilidad de falla (última predicción, 29 sep)", fontsize=8.5)
    ax1.legend(fontsize=7.5, frameon=False, loc="lower right")
    estilo_eje(ax1)
    bg.text(0.035, 0.625, "COM-B-003 y MEZ-C-006 están en riesgo Alto, y ambos subieron\nmás de 0,2 en dos semanas",
            fontsize=10.5, fontweight="bold", color=AZUL_OSC, va="center", linespacing=1.25)
    bg.text(0.035, 0.57, "KPI 1 · barras ordenadas por riesgo; el círculo vacío es la predicción anterior", fontsize=7.5, color=GRIS, va="center")

    # --- Gráfico 2 (derecha arriba): temperatura diaria por equipo -> KPI 2
    panel(bg, 0.4733, 0.355, 0.5067, 0.305)
    ax2 = fig.add_axes([0.525, 0.405, 0.42, 0.185])
    td = d["temp_dia"]; dias = td.index
    for e in td.columns:
        if e != "COM-B-003":
            ax2.plot(dias, td[e], color=GRIS_CLARO, lw=1.1)
    ax2.plot(dias, td["COM-B-003"], color=ROJO, lw=2.4)
    ax2.axhline(UMBRAL_TEMP, color=AZUL_OSC, lw=0.9, ls="--"); ax2.text(dias[0], UMBRAL_TEMP + 0.8, "Umbral 70 °C", fontsize=7.5, color=AZUL_OSC)
    ax2.text(dias[-1], td["COM-B-003"].iloc[-1], f"  COM-B-003\n  {coma(td['COM-B-003'].iloc[-1])} °C", fontsize=8, color=ROJO, va="center", fontweight="bold")
    ax2.text(dias[-1], td.drop(columns="COM-B-003").iloc[-1].mean(), "  Otros 5 equipos", fontsize=8, color=GRIS, va="center")
    ax2.set_xlim(dias[0], dias[-1] + pd.Timedelta(days=2.8)); ax2.set_ylabel("°C (promedio diario)", fontsize=8)
    ax2.set_xticks(dias[::2]); ax2.set_xticklabels([f"{x:%d}" for x in dias[::2]]); ax2.set_xlabel("Día de septiembre de 2026", fontsize=8)
    estilo_eje(ax2); ax2.grid(axis="y", alpha=0.18)
    bg.text(0.488, 0.637, f"El COM-B-003 sube de {coma(td['COM-B-003'].iloc[0])} a {coma(td['COM-B-003'].iloc[-1])} °C en 10 días; ningún otro equipo pasa de 70 °C",
            fontsize=10, fontweight="bold", color=AZUL_OSC, va="center")
    bg.text(0.488, 0.615, "KPI 2 · líneas por equipo, con el equipo crítico resaltado", fontsize=7.5, color=GRIS, va="center")

    # --- Gráfico 3 (derecha abajo): vibración promedio por equipo -> KPI 3
    panel(bg, 0.4733, 0.04, 0.5067, 0.295)
    ax3 = fig.add_axes([0.555, 0.085, 0.395, 0.16])
    v = d["vib_prom"].sort_values()
    ax3.barh(v.index, v.values, color=[ROJO if x >= UMBRAL_VIB else GRIS for x in v], height=0.62)
    for yy, x in enumerate(v.values):
        ax3.text(x + 0.08, yy, coma(x), fontsize=8, va="center", fontweight="bold" if x >= UMBRAL_VIB else "normal", color=ROJO if x >= UMBRAL_VIB else AZUL_OSC)
    ax3.axvline(UMBRAL_VIB, color=AZUL_OSC, lw=0.9, ls="--"); ax3.text(UMBRAL_VIB, len(v) - 0.3, "Umbral 4,5 mm/s (supuesto)", fontsize=7.5, ha="center", color=AZUL_OSC)
    ax3.set_xlim(0, 7); ax3.set_ylim(-0.6, len(v) + 0.2); ax3.set_xlabel("Vibración promedio (mm/s)", fontsize=8)
    estilo_eje(ax3); ax3.tick_params(axis="y", labelsize=7.5)
    bg.text(0.488, 0.315, f"Solo el COM-B-003 supera el umbral de vibración ({coma(v.iloc[-1])} frente a {coma(UMBRAL_VIB)} mm/s)",
            fontsize=10, fontweight="bold", color=AZUL_OSC, va="center")
    bg.text(0.488, 0.293, "KPI 3 · barras ordenadas contra el umbral", fontsize=7.5, color=GRIS, va="center")

    bg.text(0.02, 0.015, "Boceto con datos sintéticos del caso (Semanas 7 y 10). Los umbrales de 70 °C, 0,40/0,70 y 4,5 mm/s son supuestos de ilustración.", fontsize=7.5, color=GRIS)
    fig.savefig(SALIDA / "boceto_dashboard.png")
    plt.close(fig)
    print("[SALIDA] salida/kpis.csv · salida/boceto_dashboard.png")


def main() -> None:
    SALIDA.mkdir(exist_ok=True)
    d = cargar()
    k = tabla_kpis(d)
    boceto(d, k)


if __name__ == "__main__":
    main()
