import streamlit as st
import pandas as pd
import plotly.express as px
import matplotlib.pyplot as plt

# -----------------------------
# CONFIGURACIÓN DE LA PÁGINA
# -----------------------------
st.set_page_config(
    page_title="Análisis de Producción Industrial",
    page_icon="🏭",
    layout="wide"
)

st.title("🏭 Dashboard de Producción Industrial")

st.markdown("""
Esta aplicación permite analizar el desempeño de las líneas de producción,
visualizando indicadores clave y métricas operativas.
""")

# -----------------------------
# CARGA DE DATOS
# -----------------------------
@st.cache_data
def cargar_datos():
    df = pd.read_csv("ProdInd.csv", encoding="latin1")
    
    # Convertir fecha
    df["fecha"] = pd.to_datetime(df["fecha"])
    
    return df

try:
    df = cargar_datos()

except FileNotFoundError:
    st.error("❌ No se encontró el archivo 'ProdInd.csv'")
    st.stop()

# -----------------------------
# SIDEBAR - FILTROS
# -----------------------------
st.sidebar.header("🔎 Filtros")

lineas = st.sidebar.multiselect(
    "Selecciona línea(s) de producción",
    options=df["linea"].unique(),
    default=df["linea"].unique()
)

turnos = st.sidebar.multiselect(
    "Selecciona turno(s)",
    options=df["turno"].unique(),
    default=df["turno"].unique()
)

# Aplicar filtros
df_filtrado = df[
    (df["linea"].isin(lineas)) &
    (df["turno"].isin(turnos))
]

# -----------------------------
# CÁLCULO DE INDICADORES
# -----------------------------
produccion_total = df_filtrado["unidades_producidas"].sum()

defectos_total = df_filtrado["unidades_defectuosas"].sum()

tasa_defectos = (
    defectos_total / produccion_total
    if produccion_total > 0 else 0
)

tiempo_promedio = df_filtrado["tiempo_operacion_min"].mean()

productividad = (
    produccion_total / df_filtrado["tiempo_operacion_min"].sum()
    if df_filtrado["tiempo_operacion_min"].sum() > 0 else 0
)

# -----------------------------
# MÉTRICAS PRINCIPALES
# -----------------------------
st.subheader("📊 Indicadores principales")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Producción Total",
    f"{produccion_total:,.0f}"
)

col2.metric(
    "Tasa de Defectos",
    f"{tasa_defectos:.2%}"
)

col3.metric(
    "Tiempo Promedio Operación",
    f"{tiempo_promedio:.1f} min"
)

col4.metric(
    "Productividad por Minuto",
    f"{productividad:.2f}"
)

# -----------------------------
# GRÁFICO TEMPORAL
# -----------------------------
st.subheader("📈 Producción a lo largo del tiempo")

produccion_fecha = (
    df_filtrado
    .groupby("fecha")["unidades_producidas"]
    .sum()
    .reset_index()
)

fig_line = px.line(
    produccion_fecha,
    x="fecha",
    y="unidades_producidas",
    markers=True,
    title="Unidades producidas por fecha"
)

fig_line.update_layout(
    xaxis_title="Fecha",
    yaxis_title="Unidades producidas"
)

st.plotly_chart(fig_line, use_container_width=True)

# -----------------------------
# TASA DE DEFECTOS POR LÍNEA
# -----------------------------
st.subheader("⚠️ Tasa de defectos por línea")

defectos_linea = (
    df_filtrado
    .groupby("linea")
    .agg({
        "unidades_producidas": "sum",
        "unidades_defectuosas": "sum"
    })
)

defectos_linea["tasa_defectos"] = (
    defectos_linea["unidades_defectuosas"] /
    defectos_linea["unidades_producidas"]
)

fig, ax = plt.subplots(figsize=(8, 5))

ax.bar(
    defectos_linea.index,
    defectos_linea["tasa_defectos"]
)

ax.set_title("Tasa de defectos por línea")
ax.set_xlabel("Línea")
ax.set_ylabel("Tasa de defectos")

st.pyplot(fig)

# -----------------------------
# TABLA DE DATOS
# -----------------------------
st.subheader("📋 Datos filtrados")

st.dataframe(
    df_filtrado,
    use_container_width=True
)

# -----------------------------
# DESCARGA DE DATOS
# -----------------------------
csv = df_filtrado.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Descargar datos filtrados",
    data=csv,
    file_name="datos_filtrados.csv",
    mime="text/csv"
)

# -----------------------------
# FOOTER
# -----------------------------
st.markdown("---")
st.caption("Aplicación desarrollada con Streamlit")