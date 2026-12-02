"""AdMetrics - panel interactivo (Streamlit)
Ubicación: AdMetrics/Codigos/panel.py
Se ejecuta desde la carpeta AdMetrics, con el entorno virtual activado:
    streamlit run Codigos/panel.py
Funciona con cualquier CSV de campañas: en la barra lateral se elige qué
columna es cada cosa (grupo, costo, clics y conversiones o tasa).
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Wedge
import streamlit as st

VERDE, AMARILLO, ROJO, GRIS = "#2E9E6B", "#E0A100", "#C0392B", "#9AA3B5"
COLORES = {"Invertir más": VERDE, "Mantener": AMARILLO, "Revisar": ROJO, "Sin datos": GRIS}
NINGUNA = "(ninguna)"

st.set_page_config(page_title="AdMetrics", layout="wide")
st.title("AdMetrics: panel de rendimiento de campañas")

carpeta = Path(__file__).resolve().parent.parent
archivos = sorted((carpeta / "datos").glob("*.csv"))


def a_numero(serie):
    """Convierte textos como '$16,174.00' en números."""
    if pd.api.types.is_numeric_dtype(serie):
        return serie
    return pd.to_numeric(serie.astype(str).str.replace(r"[$,]", "", regex=True), errors="coerce")


@st.cache_data
def cargar(ruta):
    return pd.read_csv(ruta)


def adivinar(columnas, palabras, excluir=(), con_ninguna=False):
    """Posición de la primera columna cuyo nombre contiene alguna de las palabras."""
    for p in palabras:
        for i, c in enumerate(columnas):
            if p in c.lower() and not any(e in c.lower() for e in excluir):
                return i + 1 if con_ninguna else i
    return 0


# ---------- Barra lateral: datos y columnas ----------
st.sidebar.header("Datos")
subido = st.sidebar.file_uploader("Subir un CSV", type="csv")
if subido is not None:
    df = pd.read_csv(subido)
elif archivos:
    nombre = st.sidebar.selectbox("O elegir uno de la carpeta datos", [a.name for a in archivos])
    df = cargar(str(carpeta / "datos" / nombre))
else:
    st.info("Sube un CSV desde la barra lateral o guarda uno en la carpeta datos.")
    st.stop()

cols = list(df.columns)
opc = [NINGUNA] + cols
st.sidebar.header("Columnas")
c_grupo = st.sidebar.selectbox("Comparar por", cols, index=adivinar(cols, ["channel", "canal", "campaign", "campaña", "segment"]))
c_costo = st.sidebar.selectbox("Costo o inversión", cols, index=adivinar(cols, ["cost", "spent", "gasto", "costo", "inversi"]))
c_clics = st.sidebar.selectbox("Clics", cols, index=adivinar(cols, ["click", "clic"]))
c_conv = st.sidebar.selectbox("Conversiones (cantidad)", opc,
                              index=adivinar(cols, ["total_conversion", "conversions", "conversiones"], excluir=("rate", "tasa"), con_ninguna=True))
c_tasa = st.sidebar.selectbox("Tasa de conversión (si no hay cantidad)", opc,
                              index=adivinar(cols, ["rate", "tasa"], con_ninguna=True))
c_fecha = st.sidebar.selectbox("Fecha (opcional, para ver la evolución)", opc,
                               index=adivinar(cols, ["date", "fecha"], con_ninguna=True))
prefijo = st.sidebar.text_input("Texto antes del nombre de cada grupo (opcional)", value="",
                                help="Por ejemplo: 'Campaña' para que se lea 'Campaña 1178' (el espacio se agrega solo).")

# ---------- Preparar datos ----------
d = pd.DataFrame({"grupo": df[c_grupo].astype(str), "costo": a_numero(df[c_costo]), "clics": a_numero(df[c_clics])})
if prefijo:
    d["grupo"] = prefijo.strip() + " " + d["grupo"]
if c_fecha != NINGUNA:
    d["fecha"] = pd.to_datetime(df[c_fecha], errors="coerce")
if c_conv != NINGUNA:
    d["conv"] = a_numero(df[c_conv])
elif c_tasa != NINGUNA:
    tasa = a_numero(df[c_tasa])
    if tasa.max() > 1:  # viene en porcentaje (por ejemplo 8) y no como 0,08
        tasa = tasa / 100
    d["conv"] = d["clics"] * tasa
    st.caption("Las conversiones se estiman como clics × tasa de conversión (supuesto).")
else:
    st.warning("Elige la columna de conversiones o la de tasa de conversión en la barra lateral.")
    st.stop()

if d["grupo"].nunique() > 30:
    st.warning(f"'{c_grupo}' tiene {d['grupo'].nunique()} valores distintos: elige otra columna para comparar.")
    st.stop()

# Filas imposibles: hay conversiones pero ningún clic (inflan la tasa de conversión)
sin_clics = (d["clics"] == 0) & (d["conv"] > 0)
if sin_clics.sum() > 0:
    st.sidebar.header("Calidad de los datos")
    if st.sidebar.checkbox(f"Excluir {sin_clics.sum()} filas con conversiones pero cero clics", value=False):
        d = d[~sin_clics]
    else:
        st.caption(f"Ojo: {sin_clics.sum()} filas tienen conversiones pero cero clics, y eso infla la tasa de conversión. "
                   "Puedes excluirlas desde la barra lateral.")

grupos = st.sidebar.multiselect("Mostrar", sorted(d["grupo"].unique()), default=sorted(d["grupo"].unique()))
d = d[d["grupo"].isin(grupos)]
if d.empty:
    st.info("Elige al menos un grupo.")
    st.stop()

# ---------- Resumen por grupo ----------
r = d.groupby("grupo").agg(inversion=("costo", "sum"), clics=("clics", "sum"), conversiones=("conv", "sum"))
r["costo_por_conversion"] = r["inversion"] / r["conversiones"].replace(0, np.nan)
r["tasa_conversion_pct"] = r["conversiones"] / r["clics"].replace(0, np.nan) * 100

if r["costo_por_conversion"].isna().all():
    st.warning("No se pudo calcular el costo por conversión con estas columnas.")
    st.stop()

mediana = float(r["costo_por_conversion"].median())
objetivo = st.sidebar.number_input("Costo por conversión objetivo", min_value=0.0, value=round(mediana, 2),
                                   help="Verde: igual o menor al objetivo. Amarillo: hasta 15 % por encima. Rojo: más.")


def clasificar(x):
    if pd.isna(x):
        return "Sin datos"
    if x <= objetivo:
        return "Invertir más"
    if x <= objetivo * 1.15:
        return "Mantener"
    return "Revisar"


r["vs_objetivo_pct"] = (r["costo_por_conversion"] / objetivo - 1) * 100
r["clasificacion"] = r["costo_por_conversion"].apply(clasificar)

# Aviso: si los grupos casi no se diferencian, los colores del semáforo engañan
dif = (r["costo_por_conversion"].max() / r["costo_por_conversion"].min() - 1) * 100
if len(r) > 1 and dif < 5:
    st.warning(f"Los grupos rinden casi igual: el más caro cuesta solo {dif:.1f} % más que el más barato. "
               "Los colores del semáforo marcan diferencias muy pequeñas.")

# ---------- Funciones de dibujo ----------
def lista_barras(serie, color):
    """Lista de barras horizontales con el valor al costado (estilo ranking)."""
    serie = serie.sort_values()
    fig, ax = plt.subplots(figsize=(6, 0.45 * len(serie) + 0.8))
    ax.barh(serie.index, serie.values, color=color)
    for i, v in enumerate(serie.values):
        ax.text(v, i, f" {v:,.0f}", va="center", fontsize=9)
    ax.set_xlim(0, serie.max() * 1.18)
    ax.set_xticks([])
    for lado in ("top", "right", "bottom"):
        ax.spines[lado].set_visible(False)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


def medidor(valor, objetivo):
    """Semicírculo: verde hasta el objetivo, amarillo hasta +15 %, rojo hasta +50 %."""
    tope = objetivo * 1.5
    fig, ax = plt.subplots(figsize=(5, 3))
    for desde, hasta, color in [(0, objetivo, VERDE), (objetivo, objetivo * 1.15, AMARILLO), (objetivo * 1.15, tope, ROJO)]:
        ax.add_patch(Wedge((0, 0), 1, 180 - 180 * hasta / tope, 180 - 180 * desde / tope, width=0.3, color=color))
    angulo = np.radians(180 - 180 * min(valor, tope) / tope)
    ax.plot([0, 0.85 * np.cos(angulo)], [0, 0.85 * np.sin(angulo)], color="#0B1F3A", linewidth=3)
    ax.text(0, -0.2, f"{valor:,.2f}", ha="center", fontsize=20, fontweight="bold")
    ax.text(0, -0.42, f"Objetivo: {objetivo:,.2f}", ha="center", fontsize=10, color="#5A6478")
    ax.set_xlim(-1.1, 1.1)
    ax.set_ylim(-0.55, 1.1)
    ax.axis("off")
    st.pyplot(fig)
    plt.close(fig)


# ---------- Tarjetas ----------
inv, clk, cnv = r["inversion"].sum(), r["clics"].sum(), r["conversiones"].sum()
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Inversión total", f"{inv / 1e6:,.1f} M" if inv >= 1e6 else f"{inv:,.0f}")
k2.metric("Clics", f"{clk:,.0f}")
k3.metric("Conversiones", f"{cnv:,.0f}")
k4.metric("Costo por conversión", f"{inv / cnv:,.2f}" if cnv else "-")
k5.metric("Tasa de conversión", f"{cnv / clk * 100:,.2f} %" if clk else "-")

# ---------- Fila 1: ranking de clics y medidor ----------
g1, g2 = st.columns([3, 2])
with g1:
    st.subheader("Clics por grupo")
    lista_barras(r["clics"], "#1E5BD8")
with g2:
    st.subheader("¿Es bueno el costo por conversión?")
    if cnv:
        medidor(inv / cnv, objetivo)
        st.markdown(f"Resultado general: **{clasificar(inv / cnv)}**")
        st.caption("La aguja llega al tope cuando el costo es 1,5 veces el objetivo o más.")

# ---------- Fila 2: semáforo por grupo y evolución o tasa ----------
g3, g4 = st.columns(2)
with g3:
    st.subheader("Costo por conversión (semáforo)")
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(r.index, r["costo_por_conversion"], color=[COLORES[c] for c in r["clasificacion"]])
    ax.axhline(objetivo, color="#0B1F3A", linestyle="--", linewidth=1, label=f"Objetivo: {objetivo:,.2f}")
    ax.set_ylim(0, r["costo_por_conversion"].max() * 1.25)  # deja lugar para la leyenda
    ax.set_ylabel("Costo por conversión")
    ax.legend(loc="upper right")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
with g4:
    if "fecha" in d.columns and d["fecha"].notna().any():
        st.subheader("Conversiones por mes")
        mensual = d.dropna(subset=["fecha"]).set_index("fecha")["conv"].resample("MS").sum()
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.fill_between(mensual.index, mensual.values, color="#1E5BD8", alpha=0.2)
        ax.plot(mensual.index, mensual.values, color="#1E5BD8")
        ax.set_ylim(bottom=0)
        for lado in ("top", "right"):
            ax.spines[lado].set_visible(False)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
    else:
        st.subheader("Tasa de conversión por grupo (%)")
        lista_barras(r["tasa_conversion_pct"].fillna(0), "#2E9E6B")

# ---------- Tabla ----------
st.subheader("Resumen y clasificación")
st.dataframe(r.sort_values("costo_por_conversion").round(2), width="stretch")