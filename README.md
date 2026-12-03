# AdMetrics

Análisis y panel de rendimiento de campañas publicitarias: costo, clics, conversiones y ROI por canal y por grupo.

> **Estado:** análisis inicial (avance). Los resultados son preliminares y dependen de la validez de los datos.

## Índice

1. [Planteamiento](#1-planteamiento)
2. [Objetivos](#2-objetivos)
3. [Estructura del proyecto](#3-estructura-del-proyecto)
4. [Bases de datos](#4-bases-de-datos)
5. [Herramientas](#5-herramientas)
6. [Código](#6-código)
7. [Metodología y métricas](#7-metodología-y-métricas)
8. [Resultados](#8-resultados)
9. [Problemas detectados y limitaciones](#9-problemas-detectados-y-limitaciones)
10. [Cómo ejecutar](#10-cómo-ejecutar)
11. [Próximos pasos](#11-próximos-pasos)

---

## 1. Planteamiento

Una empresa que invierte en publicidad digital reparte su presupuesto entre varios canales (Email, Facebook, Google Ads, Instagram, YouTube, sitio web) y tipos de campaña. La pregunta práctica es: **¿qué canal o qué grupo de audiencia consigue conversiones al menor costo?**

Responder requiere tres pasos: limpiar los datos (costos guardados como texto, fechas, valores faltantes o imposibles), calcular métricas comparables entre grupos (CTR, CPC, costo por conversión, ROI) y presentarlas de forma que cualquier persona del equipo pueda leerlas.

AdMetrics resuelve esto en dos partes:

- **Análisis por scripts**, que limpia el dataset de marketing, calcula las métricas y genera una tabla y dos gráficos.
- **Panel interactivo** (Streamlit), que funciona con cualquier CSV de campañas y clasifica cada grupo con un semáforo frente a un objetivo de costo por conversión.

## 2. Objetivos

**General:** medir y comparar el rendimiento de campañas publicitarias para orientar la decisión de inversión.

**Específicos:**

- Revisar la calidad de los datos: formatos, valores nulos, duplicados e inconsistencias (por ejemplo, más clics que impresiones).
- Calcular métricas de eficiencia por canal: CTR, CPC, costo por conversión y ROI promedio.
- Comparar grupos (tipo de campaña, audiencia, segmento, ubicación, idioma, empresa, duración) para identificar cuáles rinden mejor.
- Construir un panel que permita cargar otros CSV y clasificar grupos con un semáforo.
- Documentar supuestos y limitaciones, para no sacar conclusiones que los datos no sostienen.

## 3. Estructura del proyecto

```
AdMetrics/
├── Codigos/
│   ├── analisisInicial.py      Análisis completo del dataset de marketing; genera tabla y gráficos
│   ├── ReviciondeCSV.py        Revisión rápida del dataset KAG (forma, nulos, totales por campaña)
│   └── panel.py                Panel interactivo en Streamlit+
├── Datos/
│   ├── marketing_campaign_dataset.csv   Dataset principal (200 000 filas)
│   ├── KAG_conversion_data.csv          Dataset de anuncios (1 143 filas)
│   └── archive.zip                      Contiene una copia de marketing_campaign_dataset.csv
├── resultados/
│   └── resumen_por_canal.csv   Tabla generada por analisisInicial.py
├── graficos/
│   ├── costo_por_conversion_canal.png
│   └── roi_promedio_canal.png
└── venv/                       Entorno virtual de Windows (no forma parte del análisis)
```

## 4. Bases de datos

### 4.1 `marketing_campaign_dataset.csv` (principal)

- **Filas:** 200 000 campañas, sin valores nulos ni duplicados.
- **Periodo:** 1 de enero al 31 de diciembre de 2021.
- **Usado por:** `analisisInicial.py` y el panel.

| Columna | Descripción |
|---|---|
| `Campaign_ID` | Identificador de la campaña |
| `Company` | Empresa anunciante (5 valores) |
| `Campaign_Type` | Tipo de campaña: Email, Influencer, Display, Search, Social Media |
| `Target_Audience` | Audiencia objetivo (sexo y rango de edad, o "All Ages") |
| `Duration` | Duración en texto: "15 days", "30 days", "45 days" o "60 days" |
| `Channel_Used` | Canal: Email, Google Ads, YouTube, Instagram, Website, Facebook |
| `Conversion_Rate` | Tasa de conversión (entre 0,01 y 0,15). No hay conversiones observadas |
| `Acquisition_Cost` | Costo de adquisición en texto con formato `"$16,174.00"` |
| `ROI` | Retorno de inversión (entre 2 y 8) |
| `Location` | Ciudad de la campaña (5 valores) |
| `Language` | Idioma de la campaña (5 valores) |
| `Clicks` | Clics |
| `Impressions` | Impresiones |
| `Engagement_Score` | Puntaje de interacción |
| `Customer_Segment` | Segmento de cliente (5 valores) |
| `Date` | Fecha de la campaña (2021) |

### 4.2 `KAG_conversion_data.csv`

- **Filas:** 1 143 anuncios, sin valores nulos ni duplicados.
- **Contenido:** anuncios de Facebook agrupados en tres campañas (`xyz_campaign_id`: 916, 936 y 1178).
- **Usado por:** `ReviciondeCSV.py` y el panel.
- **Origen:** no está documentado en el proyecto. Conviene registrarlo.

| Columna | Descripción |
|---|---|
| `ad_id` | Identificador del anuncio |
| `xyz_campaign_id` | Identificador de la campaña (916, 936 o 1178) |
| `fb_campaign_id` | Identificador de la campaña en Facebook |
| `age` | Rango de edad: 30-34, 35-39, 40-44 o 45-49 |
| `gender` | Sexo: M o F |
| `interest` | Código numérico de interés (sin diccionario en el proyecto) |
| `Impressions` | Impresiones |
| `Clicks` | Clics |
| `Spent` | Gasto del anuncio |
| `Total_Conversion` | Conversiones totales |
| `Approved_Conversion` | Conversiones aprobadas |

## 5. Herramientas

| Herramienta | Versión | Uso en el proyecto |
|---|---|---|
| Python | 3.13.3 | Lenguaje base.
| pandas | 3.1.1 | Carga, limpieza y agregación de datos (`read_csv`, `groupby`, `agg`, `resample`) |
| NumPy | 2.5.5 | Manejo de infinitos (división por cero) y cálculos numéricos |
| Matplotlib | 3.11.2 | Gráficos estáticos (barras, medidor, evolución mensual) |
| Streamlit | 1.67.0 | Panel web interactivo |
| venv | — | Entorno virtual para aislar las dependencias |

Streamlit instala dependencias propias como altair, pyarrow y pydeck.


## 6. Código

### 6.1 `Codigos/analisisInicial.py`

Es el análisis principal del dataset de marketing. Se divide en cinco partes:

1. **Rutas:** calcula las carpetas a partir de la ubicación del script y crea `graficos/` y `resultados/` si no existen.
2. **Limpieza:** convierte `Acquisition_Cost` de texto a número (quita `$` y comas), convierte `Date` a fecha y crea `Duracion_dias`, que no se usa después. Luego imprime canales, tipos de campaña, estadísticas descriptivas y una revisión de problemas: clics en cero, impresiones en cero, costo menor o igual a cero, clics mayores que impresiones y fechas inválidas.
3. **Métricas por fila:** CTR, CPC y conversiones estimadas (`clics × tasa de conversión`). Los infinitos se reemplazan por vacíos.
4. **Comparación por dimensión:** para siete columnas (tipo de campaña, audiencia, segmento, ubicación, idioma, empresa y duración) calcula el costo por conversión de cada grupo e imprime la diferencia porcentual entre el mejor y el peor.
5. **Resumen por canal:** agrega totales por canal, calcula CTR y costo por conversión, guarda `resultados/resumen_por_canal.csv` y dibuja los dos gráficos de `graficos/`.

### 6.2 `Codigos/ReviciondeCSV.py`

Revisión exploratoria del dataset KAG. Imprime la forma del archivo, las columnas, el número de nulos, las filas con conversiones pero cero clics (204) y los totales de gasto, clics, impresiones y conversiones por campaña. Solo muestra resultados en consola y no genera archivos.

### 6.3 `Codigos/panel.py`

Panel interactivo en Streamlit. Sus funciones principales son:

- **Carga de datos:** permite subir un CSV o elegir uno de la carpeta `Datos/`.
- **Detección de columnas:** adivina qué columna es el grupo, el costo, los clics, las conversiones, la tasa y la fecha. El usuario puede cambiar cualquiera desde la barra lateral.
- **Estimación de conversiones:** si solo hay tasa de conversión, calcula `clics × tasa`. Si la tasa viene en porcentaje (por ejemplo 8 en lugar de 0,08), la convierte automáticamente.
- **Filtro de calidad:** permite excluir las filas con conversiones y cero clics.
- **Resumen por grupo:** inversión, clics, conversiones, costo por conversión y tasa de conversión.
- **Semáforo:** compara cada grupo con un objetivo de costo por conversión (por defecto, la mediana de los grupos):
  - **Invertir más:** costo menor o igual al objetivo.
  - **Mantener:** hasta 15 % por encima del objetivo.
  - **Revisar:** más de 15 % por encima.
- **Visualizaciones:** tarjetas de indicadores, medidor del costo general, ranking de clics, semáforo por grupo, evolución mensual (si hay fecha) o tasa por grupo, y una tabla final.
- **Avisos automáticos:** advierte si hay más de 30 grupos (pide elegir otra columna) y si los grupos difieren menos de 5 % (en ese caso los colores engañan).

## 7. Metodología y métricas

| Métrica | Cálculo | Dónde se usa |
|---|---|---|
| CTR (%) | Clics / Impresiones × 100 | `analisisInicial.py` |
| CPC | Costo / Clics | `analisisInicial.py` (por fila) |
| Conversiones estimadas | Clics × Tasa de conversión | Ambos scripts y el panel |
| Costo por conversión | Costo total / Conversiones totales | Ambos scripts y el panel |
| Diferencia mejor–peor (%) | (Máximo / Mínimo − 1) × 100 | `analisisInicial.py` |
| ROI promedio | Promedio simple de la columna `ROI` | `analisisInicial.py` |
| Semáforo | Compara el costo por conversión con el objetivo | `panel.py` |

**Decisiones metodológicas:**

- **Conversiones estimadas.** El dataset de marketing no trae conversiones observadas, solo una tasa. Por eso se estiman como clics × tasa. Este es el supuesto más importante del análisis.
- **Totales y no promedios.** El costo por conversión se calcula como suma de costos entre suma de conversiones, no como promedio de costos por fila. Así una campaña pequeña no pesa igual que una grande.
- **Limpieza.** Los costos en texto se convierten a número; las fechas que no se pueden leer quedan vacías; los infinitos se reemplazan por vacíos.

## 8. Resultados

### 8.1 Rendimiento por canal (dataset de marketing, 2021)

Tabla tomada de `resultados/resumen_por_canal.csv`, ordenada de menor a mayor costo por conversión:

| Canal | Campañas | Costo total | Clics | CTR (%) | Conv. estimadas | Costo por conversión | ROI prom. |
|---|---:|---:|---:|---:|---:|---:|---:|
| Website | 33 360 | 416 593 500 | 18 414 628 | 10,02 | 1 477 710 | 281,92 | 5,01 |
| Email | 33 599 | 420 874 104 | 18 493 963 | 10,01 | 1 485 394 | 283,34 | 5,00 |
| Facebook | 32 819 | 410 595 258 | 18 037 947 | 9,98 | 1 446 290 | 283,90 | 5,02 |
| YouTube | 33 392 | 416 778 582 | 18 350 407 | 10,00 | 1 463 568 | 284,77 | 4,99 |
| Instagram | 33 392 | 417 124 850 | 18 316 654 | 9,97 | 1 462 864 | 285,14 | 4,99 |
| Google Ads | 33 438 | 418 912 314 | 18 340 807 | 9,91 | 1 468 753 | 285,22 | 5,00 |

**Lectura:** el canal más barato (Website, 281,92) y el más caro (Google Ads, 285,22) difieren solo en 1,2 %. El ROI promedio es prácticamente igual en todos los canales (entre 4,99 y 5,02). Los gráficos están en `graficos/costo_por_conversion_canal.png` y `graficos/roi_promedio_canal.png`.

### 8.2 Comparación por dimensión

Estos valores se reprodujeron con la misma lógica de `analisisInicial.py`, que imprime solo la diferencia porcentual:

| Dimensión | Grupos | Costo por conversión (mín – máx) | Diferencia mejor–peor |
|---|---:|---|---:|
| Company | 5 | 282,75 – 286,08 | 1,2 % |
| Language | 5 | 282,53 – 285,70 | 1,1 % |
| Location | 5 | 282,65 – 285,47 | 1,0 % |
| Campaign_Type | 5 | 283,33 – 285,17 | 0,7 % |
| Duration | 4 | 282,92 – 284,88 | 0,7 % |
| Target_Audience | 5 | 282,95 – 284,64 | 0,6 % |
| Customer_Segment | 5 | 283,21 – 284,88 | 0,6 % |

### 8.3 Revisión del dataset KAG (exploratoria)

Estos valores no se generan en un archivo del proyecto. Se calcularon con la misma lógica que `ReviciondeCSV.py`:

| Campaña | Gasto | Clics | CTR (%) | Conversiones | Costo por conversión | Costo por conv. aprobada |
|---|---:|---:|---:|---:|---:|---:|
| 916 | 149,71 | 113 | 0,023 | 58 | 2,58 | 6,24 |
| 936 | 2 893,37 | 1 984 | 0,024 | 537 | 5,39 | 15,81 |
| 1178 | 55 662,15 | 36 068 | 0,018 | 2 669 | 20,86 | 63,83 |
| **Total** | **58 705,23** | **38 165** | **0,018** | **3 264** | **17,99** | **54,41** |

Otros cortes del mismo dataset:

- **Por edad**, el costo por conversión sube de forma constante: 10,66 (30-34), 17,75 (35-39), 22,16 (40-44) y 30,34 (45-49).
- **Por sexo**, F cuesta 20,99 por conversión y M cuesta 14,94.
- **Concentración del gasto:** la campaña 1178 concentra el 94,8 % del gasto total. Las campañas 916 y 936 tienen muestras mucho más chicas, así que sus costos son menos confiables.
- **Conversiones aprobadas:** solo 1 079 de 3 264 conversiones (33 %) están aprobadas, por lo que el costo por conversión aprobada es unas tres veces mayor.

### 8.4 Interpretación

**Dataset de marketing.** No hay diferencias relevantes entre canales, tipos de campaña, audiencias, ubicaciones ni empresas: en todas las dimensiones el costo por conversión varía menos de 1,5 %. Además, la correlación entre ROI y tasa de conversión es prácticamente cero (r ≈ −0,001), y ninguna variable se relaciona con las demás. Ese patrón es más típico de un dataset sintético o sin señal real que de datos reales de campañas. Con estos datos, **el análisis no permite recomendar un canal sobre otro**. Lo que sí queda demostrado es que la herramienta funciona y que el panel avisa correctamente cuando los grupos no se diferencian.

**Dataset KAG.** Aquí sí hay diferencias grandes, pero están dominadas por la campaña 1178, que concentra casi todo el gasto. Las diferencias por edad y por sexo son las señales más claras, aunque son observaciones descriptivas y no demuestran causalidad.

## 9. Problemas detectados y limitaciones

### 9.1 De datos

- **Conversiones estimadas, no observadas.** En el dataset de marketing todas las conversiones son clics × tasa. Cualquier conclusión sobre costo por conversión depende de ese supuesto.
- **Posible dataset sintético.** Los patrones descritos en la sección 8.4 deben verificarse con la fuente original antes de tomar decisiones.
- **Filas imposibles en KAG.** 204 filas tienen conversiones y cero clics. Eso infla la tasa de conversión. El panel permite excluirlas, pero los scripts no las filtran.
- **Datasets no combinables.** Uno es multicanal de 2021 y el otro es de anuncios de Facebook sin fecha. No conviene unirlos ni compararlos directamente.
- **Sin pruebas estadísticas.** Los scripts muestran diferencias porcentuales, pero no prueban si esas diferencias son reales o producto del azar.
- **Copia duplicada.** `archive.zip` repite el dataset principal.

