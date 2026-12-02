"""AdMetrics - análisis inicial (avance) - VERSIÓN COMENTADA
Carga el CSV, revisa los datos, calcula métricas por canal y guarda gráficos.
Ubicación: AdMetrics/Codigos/analisis_inicial.py

El código es el mismo de siempre. Solo se agregaron comentarios (las líneas
que empiezan con #) para explicar qué hace cada parte y por qué.
Python ignora los comentarios: no cambian nada al ejecutar.
"""

# ---------------------------------------------------------------------------
# IMPORTACIONES
# ---------------------------------------------------------------------------
from pathlib import Path          # para manejar rutas de archivos y carpetas
import numpy as np                # cálculos numéricos (acá, para el valor "infinito")
import pandas as pd               # tablas de datos (DataFrame): la herramienta principal
import matplotlib.pyplot as plt   # para dibujar gráficos

# ---------- 1. Rutas ----------
carpeta = Path(__file__).resolve().parent.parent


ruta = carpeta / "datos" / "marketing_campaign_dataset.csv"
carpeta_graficos = carpeta / "graficos"
carpeta_resultados = carpeta / "resultados"

# mkdir crea la carpeta si no existe
carpeta_graficos.mkdir(exist_ok=True)
carpeta_resultados.mkdir(exist_ok=True)

# read_csv lee el archivo y devuelve un DataFrame
df = pd.read_csv(ruta)


print("Filas y columnas:", df.shape)
print("\nTipos de datos:")   # "\n" agrega un salto de línea para que se vea ordenado
# muestra el tipo de cada columna: int64 (entero), float64 (decimal),
print(df.dtypes)


# ---------- 2. Limpieza ----------
def a_numero(serie):
    """Convierte textos como '$16,174.00' en números. Si ya es número, no hace nada."""
    # Revisa que la columna ya sea numerica
    if pd.api.types.is_numeric_dtype(serie):
        return serie  # "return" devuelve el resultado y termina la función
    # Si era texto: 1) asegura que todo sea texto,
    # 2) borra los símbolos "$" y "," ,
    # 3) to_numeric convierte el texto limpio en número.
    #  lo que no se pueda convertir queda como NaN (vacío) en lugar de dar error.
    return pd.to_numeric(serie.astype(str).str.replace(r"[$,]", "", regex=True), errors="coerce")


# Usamos la función y reemplazamos la columna original por la versión numérica.
# df["nombre"] elige una columna; asignarle algo la crea o la reemplaza.
df["Acquisition_Cost"] = a_numero(df["Acquisition_Cost"])

# "30 days" -> 30: extrae solo los dígitos del texto
# (esta columna nueva no se usa más adelante, el código usa "Duration")
df["Duracion_dias"] = pd.to_numeric(df["Duration"].astype(str).str.extract(r"(\d+)")[0], errors="coerce")

# Convierte el texto de fechas en fechas reales
# si no entiende alguna, queda como NaT (vacío)
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

print("\nCanales:")
# value_counts() cuenta cuántas filas hay de cada valor
print(df["Channel_Used"].value_counts())
print("\nTipos de campaña:")
print(df["Campaign_Type"].value_counts())
print("\nResumen numérico:")
# [[...]] elige varias columnas a la vez
# describe() da el promedio, mínimo, máximo, etc. de cada una
print(df[["Conversion_Rate", "Acquisition_Cost", "ROI", "Clicks", "Impressions"]].describe())

# Problemas posibles (anotar en el informe cada decisión que se tome)
print("\nRevisión de problemas:")
# (df["Clicks"] == 0) da True o False por fila, y .sum() cuenta los True
print("Clics en cero:", (df["Clicks"] == 0).sum())
print("Impresiones en cero:", (df["Impressions"] == 0).sum())
print("Costo en cero o negativo:", (df["Acquisition_Cost"] <= 0).sum())
# también se pueden comparar dos columnas entre sí
print("Clics mayores que impresiones:", (df["Clicks"] > df["Impressions"]).sum())
# isna() marca los vacíos, acá cuenta las fechas que no se pudieron convertir
print("Fechas inválidas:", df["Date"].isna().sum())

# ---------- 3. Métricas ----------
# SUPUESTO (confirmar con Samira): la tasa de conversión se aplica sobre los clics.

# CTR: porcentaje de impresiones que terminaron en clic
df["CTR_pct"] = df["Clicks"] / df["Impressions"] * 100
# CPC: costo por clic
df["CPC"] = df["Acquisition_Cost"] / df["Clicks"]
# el dataset solo trae la tasa de conversión, así que se estima: clics x tasa
df["Conversiones_est"] = df["Clicks"] * df["Conversion_Rate"]
# dividir por cero da infinito, se reemplaza por NaN (vacío) para que no arruine los cálculos
df = df.replace([np.inf, -np.inf], np.nan)

# columnas por las que se van a comparar los grupos
dimensiones = ["Campaign_Type", "Target_Audience", "Customer_Segment", "Location", "Language", "Company", "Duration"]
# el for repite el bloque una vez por cada columna de la lista
for col in dimensiones:
    # groupby separa las filas en grupos según la columna
    # agg calcula algo por grupo, con la forma: nombre = ("columna", "operación")
    g = df.groupby(col).agg(costo=("Acquisition_Cost", "sum"), conv=("Conversiones_est", "sum"))
    # costo por conversión de cada grupo = costo total / conversiones totales
    g["costo_por_conversion"] = g["costo"] / g["conv"]
    # cuánto más caro es el peor grupo que el mejor, en %
    dif = (g["costo_por_conversion"].max() / g["costo_por_conversion"].min() - 1) * 100
    # f"..." permite poner variables entre llaves, :.1f muestra 1 decimal
    print(f"{col}: diferencia entre mejor y peor = {dif:.1f}%")

# ---------- 4. Resumen por canal ----------
# igual que el for de arriba pero solo por canal y con más métricas a la vez
# ("Campaign_ID", "count") cuenta las campañas, ("Conversion_Rate", "mean") saca el promedio
por_canal = df.groupby("Channel_Used").agg(
    campanias=("Campaign_ID", "count"),
    costo_total=("Acquisition_Cost", "sum"),
    clics=("Clicks", "sum"),
    impresiones=("Impressions", "sum"),
    conversiones_est=("Conversiones_est", "sum"),
    tasa_conversion_prom=("Conversion_Rate", "mean"),
    roi_prom=("ROI", "mean"),
)
# Se calculan con totales del canal, no con promedios de promedios
# (con promedios, una campaña chica pesaría igual que una grande)
por_canal["CTR_pct"] = por_canal["clics"] / por_canal["impresiones"] * 100
por_canal["costo_por_conversion"] = por_canal["costo_total"] / por_canal["conversiones_est"]
# ordena de menor a mayor costo por conversión (el mejor canal queda primero)
por_canal = por_canal.sort_values("costo_por_conversion")

print("\nResumen por canal (ordenado de menor a mayor costo por conversión):")
# round(2) redondea a 2 decimales, to_string() imprime la tabla completa
print(por_canal.round(2).to_string())
# guarda la tabla en un archivo CSV
por_canal.round(2).to_csv(carpeta_resultados / "resumen_por_canal.csv")


# ---------- 5. Gráficos ----------
# función que hace un gráfico de barras, se usa dos veces con datos distintos
def grafico_barras(serie, titulo, etiqueta_y, archivo):
    # fig es el lienzo y ax el gráfico, figsize es el tamaño
    fig, ax = plt.subplots(figsize=(8, 5))
    # dibuja las barras directo desde Pandas, el color es hexadecimal (azul)
    serie.plot(kind="bar", ax=ax, color="#1E5BD8")
    ax.set_title(titulo)
    ax.set_xlabel("Canal")
    ax.set_ylabel(etiqueta_y)
    # gira los nombres del eje X para que no se pisen
    plt.xticks(rotation=30, ha="right")
    # ajusta los márgenes para que no se corte nada
    plt.tight_layout()
    # guarda la imagen en la carpeta graficos
    fig.savefig(carpeta_graficos / archivo, dpi=150)
    # cierra la figura para liberar memoria
    plt.close(fig)


# cada llamada pasa los 4 datos que la función espera, en orden
grafico_barras(por_canal["costo_por_conversion"], "Costo por conversión estimada, por canal",
               "Costo por conversión", "costo_por_conversion_canal.png")
# acá el ROI va de mayor a menor, porque en el ROI más es mejor
grafico_barras(por_canal["roi_prom"].sort_values(ascending=False), "ROI promedio por canal",
               "ROI promedio", "roi_promedio_canal.png")
print("\nListo. Gráficos en:", carpeta_graficos)
print("Tabla en:", carpeta_resultados / "resumen_por_canal.csv")