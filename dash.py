import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from pathlib import Path
import os

# =========================================================
# CONFIG GENERAL
# =========================================================
st.set_page_config(
    page_title="Control Pedidos Bodega | Crossdocking",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

MANUAL_STATES_FILE = os.environ.get("MANUAL_STATES_FILE", "estados_manual_dashboard.csv")

# =========================================================
# SESSION STATE
# =========================================================
if "kpi_activo" not in st.session_state:
    st.session_state.kpi_activo = "Todos"

if "filtro_busqueda" not in st.session_state:
    st.session_state.filtro_busqueda = ""

# =========================================================
# CSS CORPORATIVO
# =========================================================
st.markdown(
    """
<style>
:root {
    --bg: #0b0c10;
    --panel: #14161b;
    --panel-2: #1b1f27;
    --border: #2a2f3a;
    --text: #f3f4f6;
    --muted: #9ca3af;
    --red: #ef4444;
    --green: #22c55e;
    --yellow: #f59e0b;
    --blue: #60a5fa;
    --purple: #a78bfa;
    --cyan: #22d3ee;
}

html, body, [class*="css"] {
    font-family: "Segoe UI", sans-serif;
}

.stApp {
    background: linear-gradient(180deg, #0b0c10 0%, #0e1117 100%);
    color: var(--text);
}

.block-container {
    padding-top: 2.5rem;
    padding-bottom: 2rem;
    max-width: 1600px;
}

.top-header {
    background: linear-gradient(90deg, #0f1116 0%, #131722 100%);
    border: 1px solid var(--border);
    border-left: 6px solid #dc2626;
    border-radius: 18px;
    padding: 24px 22px 18px 22px;
    margin-bottom: 18px;
    box-shadow: 0 6px 22px rgba(0,0,0,0.30);
    overflow: visible;
}

.brand-title {
    font-size: 30px;
    font-weight: 800;
    line-height: 1.2;
    letter-spacing: 0.4px;
    margin-top: 2px;
}

.brand-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
}

.brand-left {
    display: flex;
    align-items: center;
    gap: 14px;
}

.brand-box {
    width: 46px;
    height: 46px;
    border-radius: 12px;
    background: #dc2626;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    color: white;
    font-size: 18px;
    box-shadow: 0 0 18px rgba(220,38,38,0.35);
}

.brand-sub {
    font-size: 12px;
    color: #ef4444;
    letter-spacing: 2px;
    margin-top: 4px;
    text-transform: uppercase;
}

.brand-right {
    text-align: right;
}

.live-pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    color: #d1d5db;
    font-size: 13px;
    margin-bottom: 6px;
}

.live-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #22c55e;
    box-shadow: 0 0 12px rgba(34,197,94,0.7);
    animation: pulse 2s infinite;
}

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.4; }
}

.right-date {
    color: #a1a1aa;
    font-size: 14px;
}

.panel-card {
    background: linear-gradient(180deg, #151922 0%, #12151b 100%);
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 14px;
    margin-bottom: 16px;
    box-shadow: 0 8px 20px rgba(0,0,0,0.22);
}

.metric-card {
    background: linear-gradient(180deg, #171a21 0%, #13161b 100%);
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 16px 18px;
    min-height: 125px;
    box-shadow: 0 10px 24px rgba(0,0,0,0.25);
    margin-bottom: 10px;
    transition: border-color 0.2s;
}

.metric-card:hover {
    border-color: #4b5563;
}

.metric-red { border-left: 4px solid #ef4444; }
.metric-green { border-left: 4px solid #22c55e; }
.metric-yellow { border-left: 4px solid #f59e0b; }
.metric-blue { border-left: 4px solid #60a5fa; }
.metric-purple { border-left: 4px solid #a78bfa; }
.metric-cyan { border-left: 4px solid #22d3ee; }

.metric-label {
    color: #a1a1aa;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 2px;
    margin-bottom: 8px;
    font-weight: 700;
}

.metric-value {
    font-size: 28px;
    font-weight: 800;
    color: white;
    line-height: 1.0;
}

.metric-sub {
    color: #71717a;
    font-size: 13px;
    margin-top: 8px;
}

.semaforo-badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.5px;
}

.sem-critico { background: #7f1d1d; color: #fca5a5; }
.sem-alerta   { background: #78350f; color: #fcd34d; }
.sem-ok       { background: #14532d; color: #86efac; }
.sem-seguimiento { background: #1e3a5f; color: #93c5fd; }

.small-note {
    color: #9ca3af;
    font-size: 12px;
}

div[data-testid="stDateInput"] label,
div[data-testid="stSelectbox"] label,
div[data-testid="stMultiSelect"] label,
div[data-testid="stTextInput"] label,
div[data-testid="stRadio"] label,
div[data-testid="stTextArea"] label {
    color: #d1d5db !important;
    font-weight: 600;
}

div[data-testid="stTextInput"] input,
div[data-testid="stDateInput"] input,
div[data-baseweb="select"] > div,
textarea {
    background-color: #0f1319 !important;
    color: white !important;
    border: 1px solid #2b3240 !important;
    border-radius: 10px !important;
}

.stButton > button {
    width: 100%;
    border-radius: 10px;
    min-height: 44px;
    font-weight: 700;
    border: 1px solid #2d3340;
    background: linear-gradient(180deg, #dc2626 0%, #b91c1c 100%);
    color: white;
}

.stDownloadButton > button {
    width: 100%;
    border-radius: 10px;
    height: 42px;
    font-weight: 700;
    border: 1px solid #2d3340;
    background: linear-gradient(180deg, #1f2937 0%, #111827 100%);
    color: white;
}

hr {
    border: none;
    border-top: 1px solid #262b36;
    margin: 1rem 0 1rem 0;
}

/* Mejora: scrollbar oscura en tablas */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #0e1117; }
::-webkit-scrollbar-thumb { background: #374151; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #4b5563; }
</style>
    """,
    unsafe_allow_html=True,
)

# =========================================================
# HELPERS
# =========================================================
def format_int(n):
    try:
        return f"{int(n):,}".replace(",", ".")
    except:
        return "0"


def format_pct(x):
    try:
        return f"{x:.1f}%"
    except:
        return "0.0%"


def metric_card_html(title, value, subtitle="", color_class="metric-red"):
    return f"""
    <div class="metric-card {color_class}">
        <div class="metric-label">{title}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-sub">{subtitle}</div>
    </div>
    """


def semaforo_badge_html(nivel):
    clases = {
        "Crítico": "sem-critico",
        "Alerta": "sem-alerta",
        "OK": "sem-ok",
        "Seguimiento": "sem-seguimiento",
    }
    clase = clases.get(nivel, "sem-ok")
    return f'<span class="semaforo-badge {clase}">{nivel}</span>'


def limpiar_custom2(valor):
    if pd.isna(valor):
        return np.nan
    texto = str(valor).strip()
    try:
        num = float(texto)
        if num.is_integer():
            return str(int(num))
        return str(num)
    except:
        return texto


def normalizar_columna_texto(serie):
    return serie.apply(lambda x: np.nan if pd.isna(x) or str(x).strip().lower() == "nan" else str(x).strip())


def safe_text_value(x):
    if pd.isna(x):
        return np.nan
    s = str(x).strip()
    return np.nan if s.lower() == "nan" or s == "" else s


def safe_contains(series, pattern):
    return series.apply(lambda x: pattern.lower() in str(x).lower() if pd.notna(x) else False)


def primer_no_nulo(serie):
    serie = serie.dropna()
    return serie.iloc[0] if len(serie) > 0 else np.nan


def resolver_estado_orden(grupo):
    valores = set(grupo.dropna().astype(str).str.strip())
    if "Rechazada" in valores:
        return "Rechazada"
    elif "Pendiente" in valores:
        return "Pendiente"
    elif "Aprobada" in valores:
        return "Aprobada"
    return primer_no_nulo(grupo)


def resolver_motivo(grupo_estado, grupo_motivo):
    mask_rech = grupo_estado.astype(str).str.strip() == "Rechazada"
    motivos_rech = grupo_motivo[mask_rech].dropna()
    if len(motivos_rech) > 0:
        return motivos_rech.iloc[0]
    return primer_no_nulo(grupo_motivo)


def resolver_concepto(grupo_estado, grupo_concepto):
    mask_rech = grupo_estado.astype(str).str.strip() == "Rechazada"
    conceptos_rech = grupo_concepto[mask_rech].dropna()
    if len(conceptos_rech) > 0:
        return conceptos_rech.iloc[0]
    return primer_no_nulo(grupo_concepto)


def inferir_estado_manual_default(concepto, estado_original):
    concepto = str(concepto).strip().lower()
    estado_original = str(estado_original).strip().lower()

    if estado_original == "aprobada":
        return "Cierre exitoso"
    if estado_original == "pendiente":
        return "Pendiente operacional"

    if "redespacho" in concepto:
        return "Pendiente reinyecto"
    if "devol" in concepto:
        return "Pendiente recepción LI"
    if "valid" in concepto:
        return "Pendiente validación"
    return "Sin gestión"


def clasificar_alerta(row):
    estado = str(row.get("Estado de la órden", "")).strip()
    fuera_sla = str(row.get("Fuera SLA", "No")).strip()
    estado_manual = str(row.get("Estado Manual", "")).strip()

    if fuera_sla == "Sí":
        return "Crítico"
    if estado == "Rechazada" and estado_manual in ["Sin gestión", "Pendiente recepción LI", "Pendiente reinyecto", "Pendiente validación"]:
        return "Alerta"
    if estado == "Pendiente":
        return "Seguimiento"
    return "OK"


def to_excel_bytes(df):
    from io import BytesIO
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Reporte")
    return output.getvalue()


# =========================================================
# PERSISTENCIA DE ESTADOS MANUALES
# =========================================================
def cargar_estados_manual():
    path = Path(MANUAL_STATES_FILE)
    if path.exists():
        try:
            df = pd.read_csv(path, dtype=str)
            return df.fillna("")
        except:
            return pd.DataFrame(columns=[
                "flujo_id", "Estado Manual", "Subestado", "Responsable", "Observación", "Fecha Gestión", "Fecha Cierre", "Resultado Final"
            ])
    return pd.DataFrame(columns=[
        "flujo_id", "Estado Manual", "Subestado", "Responsable", "Observación", "Fecha Gestión", "Fecha Cierre", "Resultado Final"
    ])


def guardar_estado_manual(flujo_id, estado_manual, subestado, responsable, observacion, fecha_gestion, fecha_cierre, resultado_final):
    df_manual = cargar_estados_manual()
    mask = df_manual["flujo_id"] == str(flujo_id)

    nuevo = pd.DataFrame([{
        "flujo_id": str(flujo_id),
        "Estado Manual": estado_manual,
        "Subestado": subestado,
        "Responsable": responsable,
        "Observación": observacion,
        "Fecha Gestión": str(fecha_gestion) if fecha_gestion else "",
        "Fecha Cierre": str(fecha_cierre) if fecha_cierre else "",
        "Resultado Final": resultado_final,
    }])

    if mask.any():
        df_manual = df_manual[~mask]

    df_manual = pd.concat([df_manual, nuevo], ignore_index=True)
    df_manual.to_csv(MANUAL_STATES_FILE, index=False, encoding="utf-8-sig")


# =========================================================
# CARGA Y PROCESAMIENTO
# =========================================================
@st.cache_data(show_spinner=False)
def cargar_y_procesar_excel(archivo_excel):
    df = pd.read_excel(archivo_excel, sheet_name="Preliquidaciones Bodega")
    df.columns = [str(c).strip() for c in df.columns]

    columnas_requeridas = [
        "custom_2", "Fecha Plan", "Código del Vehículo", "Código de Orden",
        "Código Ítem", "Estado de la órden", "Comuna", "Motivo",
        "Descripción Ítem", "Conductor", "Código de Proveedor",
        "Fecha de compromiso máx", "Despacho", "Concepto"
    ]
    columnas_opcionales = [
        "Fecha Reingreso", "Estado de la órden.1", "Estado de la orden Final", "Recepcionado LI",
        "Devolución a L.I", "Intento", "Cobro Transporte", "Cobro Bodega"
    ]
    for col in columnas_opcionales:
        if col not in df.columns:
            df[col] = np.nan

    faltantes = [c for c in columnas_requeridas if c not in df.columns]
    if faltantes:
        raise ValueError(f"Faltan columnas requeridas: {faltantes}")

    df["custom_2"] = df["custom_2"].apply(limpiar_custom2)
    df = df[df["custom_2"].notna()].copy()

    for col_fecha in ["Fecha Plan", "Fecha de compromiso máx", "Despacho", "Fecha Reingreso"]:
        df[col_fecha] = pd.to_datetime(df[col_fecha], errors="coerce", dayfirst=True)

    if "Intento" in df.columns:
        df["Intento"] = pd.to_numeric(df["Intento"], errors="coerce")
    else:
        df["Intento"] = np.nan

    columnas_texto = [
        "Estado de la órden", "Motivo", "Comuna", "Descripción Ítem",
        "Conductor", "Código de Proveedor", "Concepto", "Código del Vehículo",
        "Código Ítem", "Código de Orden", "Estado de la órden.1",
        "Estado de la orden Final", "Recepcionado LI", "Devolución a L.I", "Cobro Transporte", "Cobro Bodega"
    ]

    for col in columnas_texto:
        df[col] = df[col].apply(safe_text_value)

    df["Fecha Plan_norm"] = df["Fecha Plan"].dt.normalize()
    df["flujo_id"] = df["custom_2"].astype(str) + " | " + df["Fecha Plan_norm"].astype(str)

    rows = []
    for flujo_id, g in df.groupby("flujo_id", dropna=True):
        mask_rech = g["Estado de la órden"].astype(str).str.strip().eq("Rechazada")
        g_rech = g[mask_rech].copy() if mask_rech.any() else g.copy()

        fecha_reingreso_val = primer_no_nulo(g_rech["Fecha Reingreso"]) if "Fecha Reingreso" in g_rech.columns else np.nan
        estado_segunda_salida = primer_no_nulo(g_rech["Estado de la órden.1"]) if "Estado de la órden.1" in g_rech.columns else np.nan
        estado_final = primer_no_nulo(g_rech["Estado de la orden Final"]) if "Estado de la orden Final" in g_rech.columns else np.nan
        recepcionado_li = primer_no_nulo(g_rech["Recepcionado LI"]) if "Recepcionado LI" in g_rech.columns else np.nan

        if pd.notna(estado_final):
            trazabilidad_estado = str(estado_final).strip()
        elif pd.notna(estado_segunda_salida):
            trazabilidad_estado = str(estado_segunda_salida).strip()
        elif pd.notna(fecha_reingreso_val):
            trazabilidad_estado = "Reingresado"
        elif pd.notna(recepcionado_li):
            trazabilidad_estado = "Recepcionado LI"
        elif resolver_estado_orden(g["Estado de la órden"]) == "Rechazada":
            trazabilidad_estado = "Pendiente gestión post rechazo"
        else:
            trazabilidad_estado = "Sin novedad"

        rows.append({
            "flujo_id": flujo_id,
            "custom_2": primer_no_nulo(g["custom_2"]),
            "Fecha Plan": g["Fecha Plan"].min(),
            "Despacho": g["Despacho"].min(),
            "Fecha de compromiso máx": g["Fecha de compromiso máx"].min(),
            "Código de Proveedor": primer_no_nulo(g["Código de Proveedor"]),
            "Código del Vehículo": primer_no_nulo(g["Código del Vehículo"]),
            "Conductor": primer_no_nulo(g["Conductor"]),
            "Comuna": primer_no_nulo(g["Comuna"]),
            "Estado de la órden": resolver_estado_orden(g["Estado de la órden"]),
            "Motivo": resolver_motivo(g["Estado de la órden"], g["Motivo"]),
            "Concepto": resolver_concepto(g["Estado de la órden"], g["Concepto"]),
            "Cantidad Ítems": g["Código Ítem"].nunique(),
            "Cantidad Filas": len(g),
            "Código Orden ejemplo": primer_no_nulo(g["Código de Orden"]),
            "Fecha Reingreso": fecha_reingreso_val,
            "Estado de la órden.1": estado_segunda_salida,
            "Estado de la orden Final": estado_final,
            "Recepcionado LI": recepcionado_li,
            "Trazabilidad Post Rechazo": trazabilidad_estado,
            "Devolución a L.I": primer_no_nulo(g_rech["Devolución a L.I"]) if "Devolución a L.I" in g_rech.columns else np.nan,
            "Cobro Transporte": primer_no_nulo(g_rech["Cobro Transporte"]) if "Cobro Transporte" in g_rech.columns else np.nan,
            "Cobro Bodega": primer_no_nulo(g_rech["Cobro Bodega"]) if "Cobro Bodega" in g_rech.columns else np.nan,
            "Intento": pd.to_numeric(g["Intento"], errors="coerce").max(),
        })

    flujos = pd.DataFrame(rows)

    flujos["Fuera SLA"] = np.where(
        (flujos["Despacho"].notna()) &
        (flujos["Fecha de compromiso máx"].notna()) &
        (flujos["Despacho"] > flujos["Fecha de compromiso máx"]),
        "Sí", "No"
    )

    flujos["Estado Manual Default"] = flujos.apply(
        lambda r: inferir_estado_manual_default(r["Concepto"], r["Estado de la órden"]), axis=1
    )

    manual = cargar_estados_manual()
    if not manual.empty:
        flujos = flujos.merge(manual, on="flujo_id", how="left")
    else:
        for c in ["Estado Manual", "Subestado", "Responsable", "Observación", "Fecha Gestión", "Fecha Cierre", "Resultado Final"]:
            flujos[c] = ""

    flujos["Estado Manual"] = flujos["Estado Manual"].replace("", np.nan)
    flujos["Estado Manual"] = flujos["Estado Manual"].fillna(flujos["Estado Manual Default"])
    flujos["Subestado"] = flujos["Subestado"].fillna("")
    flujos["Responsable"] = flujos["Responsable"].fillna("")
    flujos["Observación"] = flujos["Observación"].fillna("")
    flujos["Fecha Gestión"] = flujos["Fecha Gestión"].fillna("")
    flujos["Fecha Cierre"] = flujos["Fecha Cierre"].fillna("")
    flujos["Resultado Final"] = flujos["Resultado Final"].fillna("")
    flujos["Semáforo"] = flujos.apply(clasificar_alerta, axis=1)

    return df, flujos


@st.cache_data(show_spinner=False)
def filtrar_detalle_por_flujos(df_detalle, claves):
    """Recibe una tupla de claves (custom_2, Fecha Plan_norm) para evitar pasar DataFrames no hasheables."""
    if not claves:
        return pd.DataFrame()
    keys_df = pd.DataFrame(claves, columns=["custom_2", "Fecha Plan_norm"])
    detalle = df_detalle.copy()
    detalle["Fecha Plan_norm"] = pd.to_datetime(detalle["Fecha Plan"]).dt.normalize()
    detalle = detalle.merge(keys_df.drop_duplicates(), on=["custom_2", "Fecha Plan_norm"], how="inner")
    return detalle


# =========================================================
# HEADER
# =========================================================
ahora = datetime.now().strftime("%d-%m-%Y %H:%M")

st.markdown(f"""
<div class="top-header">
    <div class="brand-row">
        <div class="brand-left">
            <div class="brand-box">RT</div>
            <div>
                <div class="brand-title">DASHBOARD CROSSDOCKING</div>
                <div class="brand-sub">Gestión inventario + trazabilidad + control operativo</div>
            </div>
        </div>
        <div class="brand-right">
            <div class="live-pill"><span class="live-dot"></span> SISTEMA OPERATIVO ACTIVO</div>
            <div class="right-date">Última actualización: {ahora}</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# =========================================================
# SIDEBAR CARGA + FILTROS
# =========================================================
st.sidebar.markdown("## ⚙️ Configuración")
modo_carga = st.sidebar.radio("Origen del archivo", ["Subir archivo Excel", "Usar ruta local"])

if modo_carga == "Subir archivo Excel":
    archivo = st.sidebar.file_uploader("Sube tu archivo Excel", type=["xlsx", "xlsm", "xls"])
else:
    ruta_default = os.environ.get(
        "DASHBOARD_EXCEL_PATH",
        r"C:\Users\Cristofer Esparza\OneDrive - RockTruck (1)\Carpetas Compartidas - LOGISTICA INVERSA\prueba Dasboard.xlsx"
    )
    archivo = st.sidebar.text_input("Ruta del archivo", value=ruta_default)

if not archivo:
    st.warning("Carga un archivo Excel para comenzar.")
    st.stop()

try:
    with st.spinner("Procesando archivo..."):
        df_detalle, df_flujos = cargar_y_procesar_excel(archivo)
except Exception as e:
    st.error(f"Error al procesar el archivo: {e}")
    st.stop()

clientes = sorted(df_flujos["Código de Proveedor"].dropna().unique().tolist())
estados = sorted(df_flujos["Estado de la órden"].dropna().unique().tolist())
comunas = sorted(df_flujos["Comuna"].dropna().unique().tolist())
vehiculos = sorted(df_flujos["Código del Vehículo"].dropna().unique().tolist())
conceptos = sorted(df_flujos["Concepto"].dropna().unique().tolist())
semaforos = sorted(df_flujos["Semáforo"].dropna().unique().tolist())

fecha_min = df_flujos["Fecha Plan"].min()
fecha_max = df_flujos["Fecha Plan"].max()
fecha_default = fecha_max.date() if pd.notna(fecha_max) else pd.Timestamp.today().date()

st.sidebar.markdown("## 🔎 Filtros")
modo_analisis = st.sidebar.radio("Modo fecha", ["Día", "Rango fechas"])
nivel_analisis = st.sidebar.radio("Nivel de análisis", ["Flujo por día", "Ítem / fila"])
fecha_desde = st.sidebar.date_input("Desde", value=fecha_default)
fecha_hasta = st.sidebar.date_input("Hasta", value=fecha_default)

if modo_analisis == "Día":
    fecha_hasta = fecha_desde

fecha_desde = pd.to_datetime(fecha_desde).normalize()
fecha_hasta = pd.to_datetime(fecha_hasta).normalize()

cliente_sel = st.sidebar.multiselect("Operación / Cliente", clientes, default=clientes)
estado_sel = st.sidebar.multiselect("Estado original", estados, default=estados)
concepto_sel = st.sidebar.multiselect("Concepto", conceptos)
comuna_sel = st.sidebar.multiselect("Comuna", comunas)
vehiculo_sel = st.sidebar.multiselect("Vehículo", vehiculos)

# Mejora: semáforo con íconos visuales
st.sidebar.markdown("### 🚦 Semáforo")
sem_opciones = {
    "🔴 Crítico": "Crítico",
    "🟡 Alerta": "Alerta",
    "🟢 OK": "OK",
    "🔵 Seguimiento": "Seguimiento",
}
sem_sel_labels = st.sidebar.multiselect(
    "Nivel de alerta",
    options=list(sem_opciones.keys()),
    default=list(sem_opciones.keys())
)
semaforo_sel = [sem_opciones[l] for l in sem_sel_labels]

if fecha_desde > fecha_hasta:
    st.warning("La fecha 'Desde' no puede ser mayor que la fecha 'Hasta'.")
    st.stop()

# =========================================================
# FILTRADO BASE
# =========================================================
df_filtrado = df_flujos.copy()
df_filtrado = df_filtrado[
    (df_filtrado["Fecha Plan"].dt.normalize() >= fecha_desde) &
    (df_filtrado["Fecha Plan"].dt.normalize() <= fecha_hasta)
]

if cliente_sel:
    df_filtrado = df_filtrado[df_filtrado["Código de Proveedor"].isin(cliente_sel)]
if estado_sel:
    df_filtrado = df_filtrado[df_filtrado["Estado de la órden"].isin(estado_sel)]
if concepto_sel:
    df_filtrado = df_filtrado[df_filtrado["Concepto"].isin(concepto_sel)]
if comuna_sel:
    df_filtrado = df_filtrado[df_filtrado["Comuna"].isin(comuna_sel)]
if vehiculo_sel:
    df_filtrado = df_filtrado[df_filtrado["Código del Vehículo"].isin(vehiculo_sel)]
if semaforo_sel:
    df_filtrado = df_filtrado[df_filtrado["Semáforo"].isin(semaforo_sel)]

# Mejora: pasar claves como tuplas para que cache funcione correctamente
claves_flujos = list(
    df_filtrado[["custom_2", "Fecha Plan"]].assign(
        Fecha_Plan_norm=df_filtrado["Fecha Plan"].dt.normalize()
    )[["custom_2", "Fecha_Plan_norm"]].itertuples(index=False, name=None)
)
df_detalle_filtrado = filtrar_detalle_por_flujos(df_detalle, tuple(claves_flujos))

if nivel_analisis == "Flujo por día":
    base_kpi = df_filtrado.copy()
    unidad = "Flujos"
else:
    base_kpi = df_detalle_filtrado.copy()
    unidad = "Ítems / filas"

st.caption(f"Período analizado: {fecha_desde.strftime('%d-%m-%Y')} al {fecha_hasta.strftime('%d-%m-%Y')} | Nivel: {unidad} | Registros: {format_int(len(base_kpi))}")

# =========================================================
# KPI CALCULADOS
# =========================================================
def calcular_kpis(base_kpi, nivel_analisis):
    if nivel_analisis == "Flujo por día":
        total = len(base_kpi)
        aprobados = len(base_kpi[base_kpi["Estado de la órden"] == "Aprobada"])
        rechazados = len(base_kpi[base_kpi["Estado de la órden"] == "Rechazada"])
        pendientes = len(base_kpi[base_kpi["Estado de la órden"] == "Pendiente"])
        fuera_sla = len(base_kpi[base_kpi["Fuera SLA"] == "Sí"])
        estado_final_norm = (
            base_kpi["Estado de la orden Final"]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )
        sin_gestion = len(base_kpi[estado_final_norm == ""])
        cierre_exitoso = len(base_kpi[estado_final_norm.isin(["aprobado", "aprobada", "rechazado", "rechazada"])])
    else:
        total = len(base_kpi)
        aprobados = len(base_kpi[base_kpi["Estado de la órden"] == "Aprobada"])
        rechazados = len(base_kpi[base_kpi["Estado de la órden"] == "Rechazada"])
        pendientes = len(base_kpi[base_kpi["Estado de la órden"] == "Pendiente"])
        despacho_dt = pd.to_datetime(base_kpi["Despacho"], errors="coerce", dayfirst=True)
        compromiso_dt = pd.to_datetime(base_kpi["Fecha de compromiso máx"], errors="coerce", dayfirst=True)
        fuera_sla = len(base_kpi[(despacho_dt.notna()) & (compromiso_dt.notna()) & (despacho_dt > compromiso_dt)])
        estado_final_norm = (
            base_kpi["Estado de la orden Final"]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )
        sin_gestion = len(base_kpi[estado_final_norm == ""])
        cierre_exitoso = aprobados

    efectividad = (aprobados / total * 100) if total else 0
    tasa_rechazo = (rechazados / total * 100) if total else 0
    tasa_pendiente = (pendientes / total * 100) if total else 0
    tasa_sla = (fuera_sla / total * 100) if total else 0

    return {
        "total": total,
        "aprobados": aprobados,
        "rechazados": rechazados,
        "pendientes": pendientes,
        "fuera_sla": fuera_sla,
        "sin_gestion": sin_gestion,
        "cierre_exitoso": cierre_exitoso,
        "efectividad": efectividad,
        "tasa_rechazo": tasa_rechazo,
        "tasa_pendiente": tasa_pendiente,
        "tasa_sla": tasa_sla,
    }

kpis = calcular_kpis(base_kpi, nivel_analisis)

# =========================================================
# KPI TOP
# =========================================================
k1, k2, k3, k4, k5, k6 = st.columns(6)
with k1:
    st.markdown(metric_card_html("Total", format_int(kpis["total"]), f"{unidad} del período", "metric-red"), unsafe_allow_html=True)
    if st.button("Ver total", key="kpi_total"):
        st.session_state.kpi_activo = "Todos"
        st.rerun()
with k2:
    st.markdown(metric_card_html("Aprobados", format_int(kpis["aprobados"]), format_pct(kpis["efectividad"]), "metric-green"), unsafe_allow_html=True)
    if st.button("Ver aprobados", key="kpi_ap"):
        st.session_state.kpi_activo = "Aprobada"
        st.rerun()
with k3:
    st.markdown(metric_card_html("Rechazados", format_int(kpis["rechazados"]), format_pct(kpis["tasa_rechazo"]), "metric-red"), unsafe_allow_html=True)
    if st.button("Ver rechazados", key="kpi_rj"):
        st.session_state.kpi_activo = "Rechazada"
        st.rerun()
with k4:
    st.markdown(metric_card_html("Pendientes", format_int(kpis["pendientes"]), format_pct(kpis["tasa_pendiente"]), "metric-yellow"), unsafe_allow_html=True)
    if st.button("Ver pendientes", key="kpi_pd"):
        st.session_state.kpi_activo = "Pendiente"
        st.rerun()
with k5:
    st.markdown(metric_card_html("Fuera SLA", format_int(kpis["fuera_sla"]), format_pct(kpis["tasa_sla"]), "metric-purple"), unsafe_allow_html=True)
    if st.button("Ver fuera SLA", key="kpi_sla"):
        st.session_state.kpi_activo = "Fuera SLA"
        st.rerun()
with k6:
    st.markdown(metric_card_html("Sin gestión", format_int(kpis["sin_gestion"]), "Pendientes de acción", "metric-blue"), unsafe_allow_html=True)
    if st.button("Ver sin gestión", key="kpi_sg"):
        st.session_state.kpi_activo = "Sin gestión"
        st.rerun()

# =========================================================
# DATASET APERTURADO SEGÚN KPI
# =========================================================
if nivel_analisis == "Flujo por día":
    df_apertura = df_filtrado.copy()
else:
    df_apertura = df_detalle_filtrado.copy()

if st.session_state.kpi_activo == "Aprobada":
    df_apertura = df_apertura[df_apertura["Estado de la órden"] == "Aprobada"]
elif st.session_state.kpi_activo == "Rechazada":
    df_apertura = df_apertura[df_apertura["Estado de la órden"] == "Rechazada"]
elif st.session_state.kpi_activo == "Pendiente":
    df_apertura = df_apertura[df_apertura["Estado de la órden"] == "Pendiente"]
elif st.session_state.kpi_activo == "Fuera SLA":
    if nivel_analisis == "Flujo por día":
        df_apertura = df_apertura[df_apertura["Fuera SLA"] == "Sí"]
    else:
        despacho_dt = pd.to_datetime(df_apertura["Despacho"], errors="coerce", dayfirst=True)
        compromiso_dt = pd.to_datetime(df_apertura["Fecha de compromiso máx"], errors="coerce", dayfirst=True)
        df_apertura = df_apertura[(despacho_dt.notna()) & (compromiso_dt.notna()) & (despacho_dt > compromiso_dt)]
elif st.session_state.kpi_activo == "Sin gestión":
    estado_final_norm_ap = (
        df_apertura["Estado de la orden Final"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.lower()
    )
    df_apertura = df_apertura[estado_final_norm_ap == ""]

base_rech = df_filtrado[df_filtrado["Estado de la órden"] == "Rechazada"].copy()

# =========================================================
# DETALLE APERTURADO POR KPI
# =========================================================
st.markdown('<div class="panel-card">', unsafe_allow_html=True)
st.subheader(f"Detalle aperturado | KPI activo: {st.session_state.kpi_activo}")

if df_apertura.empty:
    st.info("No hay registros para el KPI seleccionado con los filtros actuales.")
else:
    if nivel_analisis == "Flujo por día":
        cols_apertura = [
            "Fecha Plan",
            "Código Orden ejemplo",
            "Código de Proveedor",
            "Código del Vehículo",
            "Conductor",
            "Comuna",
            "Estado de la órden",
            "Concepto",
            "Motivo",
            "Recepcionado LI",
            "Estado de la orden Final",
            "Estado Manual",
            "Fuera SLA",
            "Semáforo",
            "Trazabilidad Post Rechazo"
        ]
    else:
        cols_apertura = [
            "Fecha Plan",
            "Código de Orden",
            "Código Ítem",
            "Código de Proveedor",
            "Código del Vehículo",
            "Conductor",
            "Comuna",
            "Estado de la órden",
            "Concepto",
            "Motivo",
            "Recepcionado LI",
            "Estado de la orden Final",
            "Despacho",
            "Fecha de compromiso máx"
        ]

    cols_apertura = [c for c in cols_apertura if c in df_apertura.columns]

    c_det1, c_det2 = st.columns([1.2, 1.0])

    with c_det1:
        busqueda_detalle = st.text_input(
            "Buscar en detalle aperturado",
            value="",
            key="busqueda_detalle_kpi"
        )

    with c_det2:
        solo_abiertos = st.checkbox(
            "Mostrar solo sin estado final",
            value=False,
            key="solo_abiertos_kpi"
        )

    df_apertura_view = df_apertura.copy()

    if solo_abiertos and "Estado de la orden Final" in df_apertura_view.columns:
        estado_final_norm_det = (
            df_apertura_view["Estado de la orden Final"]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )
        df_apertura_view = df_apertura_view[estado_final_norm_det == ""]

    if busqueda_detalle.strip():
        txt = busqueda_detalle.strip().lower()

        columnas_busqueda = [c for c in [
            "Código Orden ejemplo",
            "Código de Orden",
            "Código Ítem",
            "Código de Proveedor",
            "Código del Vehículo",
            "Conductor",
            "Comuna",
            "Motivo",
            "Concepto",
            "Estado Manual"
        ] if c in df_apertura_view.columns]

        if columnas_busqueda:
            mask = False
            for col in columnas_busqueda:
                mask = mask | df_apertura_view[col].fillna("").astype(str).str.lower().str.contains(txt, na=False)
            df_apertura_view = df_apertura_view[mask]

    st.caption(f"Registros encontrados: {format_int(len(df_apertura_view))}")

    orden_cols = [c for c in ["Fecha Plan", "Código de Proveedor", "Concepto"] if c in df_apertura_view.columns]
    if orden_cols:
        st.dataframe(
            df_apertura_view[cols_apertura].sort_values(by=orden_cols),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.dataframe(
            df_apertura_view[cols_apertura],
            use_container_width=True,
            hide_index=True
        )

    st.download_button(
        "⬇️ Descargar detalle aperturado",
        data=to_excel_bytes(df_apertura_view[cols_apertura]),
        file_name=f"detalle_{st.session_state.kpi_activo.lower().replace(' ', '_')}_{fecha_desde.strftime('%Y%m%d')}_{fecha_hasta.strftime('%Y%m%d')}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        key="descargar_detalle_kpi"
    )

st.markdown('</div>', unsafe_allow_html=True)

# =========================================================
# TABS PRINCIPALES
# =========================================================
tab1, tab2, tab3 = st.tabs([
    "📊 Resumen Ejecutivo",
    "🧭 Embudo y Trazabilidad",
    "🔁 Gestión de Cobros"
])

# =========================================================
# TAB 1 - RESUMEN EJECUTIVO
# =========================================================
with tab1:
    c1, c2 = st.columns([1.7, 1.0])

    with c1:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.subheader("Evolución diaria por estado")

        if nivel_analisis == "Flujo por día":
            df_daily = (
                df_filtrado.groupby([df_filtrado["Fecha Plan"].dt.normalize(), "Estado de la órden"])
                .size()
                .reset_index(name="Cantidad")
                .rename(columns={"Fecha Plan": "Fecha"})
                .sort_values("Fecha")
            )
        else:
            tmp = df_detalle_filtrado.copy()
            tmp["Fecha"] = pd.to_datetime(tmp["Fecha Plan"], errors="coerce", dayfirst=True).dt.normalize()
            df_daily = (
                tmp.groupby(["Fecha", "Estado de la órden"])
                .size()
                .reset_index(name="Cantidad")
                .sort_values("Fecha")
            )

        if not df_daily.empty:
            fig_daily = px.line(df_daily, x="Fecha", y="Cantidad", color="Estado de la órden", markers=True, template="plotly_dark")
            fig_daily.update_layout(height=420, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=10, r=10, t=10, b=10), xaxis_title="", yaxis_title=unidad)
            st.plotly_chart(fig_daily, use_container_width=True)
        else:
            st.info("No hay datos para la selección actual.")
        st.markdown('</div>', unsafe_allow_html=True)

    with c2:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.subheader("Distribución general")
        df_estados = base_kpi["Estado de la órden"].fillna("Sin estado").value_counts().reset_index()
        df_estados.columns = ["Estado", "Cantidad"]
        fig_estado = px.pie(df_estados, names="Estado", values="Cantidad", hole=0.55, template="plotly_dark")
        fig_estado.update_layout(height=420, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig_estado, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    a1, a2, a3 = st.columns(3)

    with a1:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.subheader("Top motivos de rechazo")
        if not base_rech.empty:
            df_motivos = base_rech["Motivo"].fillna("Sin motivo").value_counts().head(10).reset_index()
            df_motivos.columns = ["Motivo", "Cantidad"]
            fig = px.bar(df_motivos, x="Cantidad", y="Motivo", orientation="h", text="Cantidad", template="plotly_dark")
            fig.update_layout(height=380, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=10, r=10, t=10, b=10), yaxis_title="")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No hay rechazos.")
        st.markdown('</div>', unsafe_allow_html=True)

    with a2:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.subheader("Top conceptos")
        if not base_rech.empty:
            df_conceptos = base_rech["Concepto"].fillna("Sin concepto").value_counts().reset_index()
            df_conceptos.columns = ["Concepto", "Cantidad"]
            fig = px.bar(df_conceptos, x="Concepto", y="Cantidad", text="Cantidad", template="plotly_dark")
            fig.update_layout(height=380, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=10, r=10, t=10, b=10), xaxis_title="")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No hay rechazos.")
        st.markdown('</div>', unsafe_allow_html=True)

    with a3:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.subheader("Top vehículos con rechazo")
        if not base_rech.empty:
            df_veh = base_rech["Código del Vehículo"].fillna("Sin vehículo").value_counts().head(10).reset_index()
            df_veh.columns = ["Vehículo", "Cantidad"]
            fig = px.bar(df_veh, x="Vehículo", y="Cantidad", text="Cantidad", template="plotly_dark")
            fig.update_layout(height=380, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=10, r=10, t=10, b=10), xaxis_title="")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No hay rechazos.")
        st.markdown('</div>', unsafe_allow_html=True)

# =========================================================
# TAB 2 - EMBUDO Y TRAZABILIDAD
# =========================================================
with tab2:
    total_plan = len(df_filtrado)
    despachado = len(df_filtrado[df_filtrado["Despacho"].notna()])
    aprobados = len(df_filtrado[df_filtrado["Estado de la órden"] == "Aprobada"])

    rechazados_df = df_filtrado[df_filtrado["Estado de la órden"] == "Rechazada"].copy()
    rechazados = len(rechazados_df)

    concepto_norm = rechazados_df["Concepto"].fillna("").astype(str).str.strip().str.lower()
    recepcionado_norm = rechazados_df["Recepcionado LI"].fillna("").astype(str).str.strip().str.lower()
    estado_final_norm = (
        rechazados_df["Estado de la orden Final"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    recepcionados_li = len(rechazados_df[recepcionado_norm == "recepcionado en li"])

    df_redespacho = rechazados_df[concepto_norm.str.contains("redesp", na=False)].copy()
    redespacho_total = len(df_redespacho)

    ef_redespacho = (
        df_redespacho["Estado de la orden Final"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.lower()
    )
    redespacho_aprobado = len(df_redespacho[ef_redespacho.str.contains("aprob", na=False)])
    redespacho_rechazado = len(df_redespacho[ef_redespacho.str.contains("rechaz", na=False)])

    df_devolucion = rechazados_df[concepto_norm.str.contains("devol", na=False)].copy()
    devolucion_total = len(df_devolucion)

    ef_devolucion = (
        df_devolucion["Estado de la orden Final"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.lower()
    )
    devolucion_aprobado = len(df_devolucion[ef_devolucion.str.contains("aprob", na=False)])
    devolucion_rechazado = len(df_devolucion[ef_devolucion.str.contains("rechaz", na=False)])
    devolucion_por_devolver = len(df_devolucion[ef_devolucion == ""])

    df_validacion = rechazados_df[concepto_norm.str.contains("valid", na=False)].copy()
    validacion_total = len(df_validacion)

    ef_validacion = (
        df_validacion["Estado de la orden Final"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.lower()
    )
    validacion_aprobado = len(df_validacion[ef_validacion.str.contains("aprob", na=False)])
    validacion_rechazado = len(df_validacion[ef_validacion.str.contains("rechaz", na=False)])
    validacion_pendiente = len(df_validacion[ef_validacion == ""])

    cobro_transporte_norm = rechazados_df["Cobro Transporte"].fillna("").astype(str).str.strip()
    cobro_bodega_norm = rechazados_df["Cobro Bodega"].fillna("").astype(str).str.strip()

    cobro_transporte_total = len(rechazados_df[cobro_transporte_norm != ""])
    cobro_bodega_total = len(rechazados_df[cobro_bodega_norm != ""])

    sin_estado_final = len(rechazados_df[estado_final_norm == ""])

    # =========================================================
    # KPI TOP
    # =========================================================
    st.markdown('<div class="panel-card">', unsafe_allow_html=True)
    st.subheader("Resumen post rechazo")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(
            metric_card_html("Rechazados", format_int(rechazados), "Base total post rechazo", "metric-red"),
            unsafe_allow_html=True
        )
    with c2:
        st.markdown(
            metric_card_html("Recepcionados LI", format_int(recepcionados_li), "Solo cuenta 'Recepcionado en LI'", "metric-blue"),
            unsafe_allow_html=True
        )
    with c3:
        st.markdown(
            metric_card_html("Sin estado final", format_int(sin_estado_final), "Pedidos aún abiertos", "metric-yellow"),
            unsafe_allow_html=True
        )
    with c4:
        pct_cierre = ((rechazados - sin_estado_final) / rechazados * 100) if rechazados else 0
        st.markdown(
            metric_card_html("Cierre post rechazo", format_pct(pct_cierre), "Rechazos con estado final definido", "metric-green"),
            unsafe_allow_html=True
        )

    st.markdown('</div>', unsafe_allow_html=True)

    # =========================================================
    # DOS EMBUDOS
    # =========================================================
    f1, f2 = st.columns(2)

    with f1:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.subheader("Embudo general")

        funnel_general_df = pd.DataFrame({
            "Etapa": [
                "Planificado",
                "Despachado",
                "Aprobado 1ra salida",
                "Rechazados",
                "Sin estado final"
            ],
            "Cantidad": [
                total_plan,
                despachado,
                aprobados,
                rechazados,
                sin_estado_final
            ]
        })

        fig_fun_general = px.funnel(
            funnel_general_df,
            x="Cantidad",
            y="Etapa",
            template="plotly_dark"
        )
        fig_fun_general.update_traces(texttemplate="%{value}", textposition="inside")
        fig_fun_general.update_layout(
            height=480,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10, r=10, t=10, b=10),
            xaxis_title="Cantidad",
            yaxis_title="Etapa"
        )
        st.plotly_chart(fig_fun_general, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with f2:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.subheader("Embudo gestión de rechazos")

        funnel_rechazos_df = pd.DataFrame({
            "Etapa": [
                "Rechazados",
                "Recepcionados LI",
                "Redespachos",
                "↳ Redespachos Aprobados",
                "↳ Redespachos Rechazados",
                "Devolución",
                "↳ Devolución Aprobada",
                "↳ Devolución Rechazada",
                "↳ Por devolver a LI",
                "Validación",
                "↳ Validación Aprobada",
                "↳ Validación Rechazada",
                "↳ Pedidos pendiente validación",
                "Cobro Transporte",
                "Cobro Bodega"
            ],
            "Cantidad": [
                rechazados,
                recepcionados_li,
                redespacho_total,
                redespacho_aprobado,
                redespacho_rechazado,
                devolucion_total,
                devolucion_aprobado,
                devolucion_rechazado,
                devolucion_por_devolver,
                validacion_total,
                validacion_aprobado,
                validacion_rechazado,
                validacion_pendiente,
                cobro_transporte_total,
                cobro_bodega_total
            ]
        })

        fig_fun_rechazos = px.funnel(
            funnel_rechazos_df,
            x="Cantidad",
            y="Etapa",
            template="plotly_dark"
        )
        fig_fun_rechazos.update_traces(texttemplate="%{value}", textposition="inside")
        fig_fun_rechazos.update_layout(
            height=480,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10, r=10, t=10, b=10),
            xaxis_title="Cantidad",
            yaxis_title="Etapa"
        )
        st.plotly_chart(fig_fun_rechazos, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # =========================================================
    # TABLA ABIERTOS
    # =========================================================
    st.markdown('<div class="panel-card">', unsafe_allow_html=True)
    pendientes_cierre_df = rechazados_df[estado_final_norm == ""].copy()

    if not pendientes_cierre_df.empty:
        st.markdown("### Pedidos pendientes de cierre")
        cols_pendientes = [
            "Fecha Plan",
            "Código Orden ejemplo",
            "Código de Proveedor",
            "Código del Vehículo",
            "Comuna",
            "Motivo",
            "Concepto",
            "Recepcionado LI",
            "Fecha Reingreso",
            "Estado de la orden Final",
            "Estado Manual"
        ]
        cols_pendientes = [c for c in cols_pendientes if c in pendientes_cierre_df.columns]

        st.dataframe(
            pendientes_cierre_df[cols_pendientes].sort_values(
                by=[c for c in ["Fecha Plan", "Concepto"] if c in cols_pendientes]
            ),
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "⬇️ Descargar pendientes de cierre",
            data=to_excel_bytes(pendientes_cierre_df[cols_pendientes]),
            file_name=f"pendientes_cierre_{fecha_desde.strftime('%Y%m%d')}_{fecha_hasta.strftime('%Y%m%d')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="descargar_pendientes_cierre"
        )
    else:
        st.success("Todos los pedidos rechazados del período ya tienen estado final.")

    st.markdown('</div>', unsafe_allow_html=True)

    # =========================================================
    # FLUJO POST RECHAZO
    # =========================================================
    st.markdown('<div class="panel-card">', unsafe_allow_html=True)
    st.subheader("Flujo post rechazo")

    if not rechazados_df.empty:
        codigo_busqueda = st.text_input("Buscar Código de Orden rechazado", value="")

        if codigo_busqueda:
            rechazados_match = rechazados_df[
                safe_contains(rechazados_df["Código Orden ejemplo"], codigo_busqueda.strip())
            ].copy()
        else:
            rechazados_match = rechazados_df.iloc[0:0].copy()

        if rechazados_match.empty:
            st.info("Ingresa un Código de Orden para revisar su flujo post rechazo.")
        else:
            fila = rechazados_match.iloc[0]

            recepcionado_li_bool = (
                str(fila.get("Recepcionado LI", "")).strip().lower() == "recepcionado en li"
            )

            fecha_reingreso = fila.get("Fecha Reingreso")
            tiene_reingreso = pd.notna(fecha_reingreso)
            estado_final = fila.get("Estado de la orden Final")
            concepto = fila.get("Concepto", "-")

            paso_1 = "✅ Rechazo en ruta"
            paso_2 = f"🧭 Concepto: {concepto if pd.notna(concepto) and str(concepto).strip() != '' else 'Sin concepto'}"
            paso_3 = "✅ Recepcionado LI" if recepcionado_li_bool else "⏳ Aún no recepcionado en LI"
            paso_4 = (
                f"✅ Salió nuevamente a ruta ({fecha_reingreso.strftime('%d-%m-%Y')})"
                if tiene_reingreso else
                "⏳ Aún no registra nueva salida"
            )
            paso_5 = (
                f"🏁 Estado final: {estado_final}"
                if pd.notna(estado_final) and str(estado_final).strip() != ""
                else "⏳ Sin estado final"
            )

            flujo_html = f'''
            <div style="display:flex; flex-direction:column; gap:12px; margin-top:8px;">
                <div style="padding:14px; border-radius:14px; border:1px solid #2a2f3a; background:#111827;">{paso_1}</div>
                <div style="text-align:center; font-size:22px; color:#9ca3af;">⬇</div>
                <div style="padding:14px; border-radius:14px; border:1px solid #2a2f3a; background:#111827;">{paso_2}</div>
                <div style="text-align:center; font-size:22px; color:#9ca3af;">⬇</div>
                <div style="padding:14px; border-radius:14px; border:1px solid #2a2f3a; background:#111827;">{paso_3}</div>
                <div style="text-align:center; font-size:22px; color:#9ca3af;">⬇</div>
                <div style="padding:14px; border-radius:14px; border:1px solid #2a2f3a; background:#111827;">{paso_4}</div>
                <div style="text-align:center; font-size:22px; color:#9ca3af;">⬇</div>
                <div style="padding:14px; border-radius:14px; border:1px solid #2a2f3a; background:#111827;">{paso_5}</div>
            </div>
            '''
            st.markdown(flujo_html, unsafe_allow_html=True)

            st.markdown("---")
            c1, c2 = st.columns(2)
            with c1:
                st.markdown(f"**Pedido:** {fila.get('Código Orden ejemplo', '-')}")
                st.markdown(f"**Cliente:** {fila.get('Código de Proveedor', '-')}")
                st.markdown(f"**Comuna:** {fila.get('Comuna', '-')}")
                st.markdown(f"**Motivo rechazo:** {fila.get('Motivo', '-')}")
            with c2:
                st.markdown(f"**Concepto:** {fila.get('Concepto', '-')}")
                st.markdown(f"**Estado manual:** {fila.get('Estado Manual', '-')}")
                st.markdown(f"**Trazabilidad actual:** {fila.get('Trazabilidad Post Rechazo', '-')}")
                st.markdown(f"**Estado final:** {fila.get('Estado de la orden Final', '-')}")

            if pd.isna(estado_final) or str(estado_final).strip() == "":
                st.warning("Este pedido aún requiere seguimiento operacional, porque sigue sin estado final.")
            else:
                st.success("Este pedido ya tiene cierre operativo definido.")
    else:
        st.info("No hay pedidos rechazados en el período seleccionado.")

    st.markdown('</div>', unsafe_allow_html=True)

# =========================================================
# TAB 3 - GESTIÓN DE COBROS
# =========================================================
with tab3:
    st.markdown('<div class="panel-card">', unsafe_allow_html=True)
    st.subheader("Control de Cobros")

    df_cobros_base = df_filtrado.copy()

    cobro_transporte_norm = df_cobros_base["Cobro Transporte"].fillna("").astype(str).str.strip()
    cobro_bodega_norm = df_cobros_base["Cobro Bodega"].fillna("").astype(str).str.strip()

    df_cobros = df_cobros_base[
        (cobro_transporte_norm != "") | (cobro_bodega_norm != "")
    ].copy()

    if df_cobros.empty:
        st.info("No hay registros con cobro transporte o cobro bodega en el período seleccionado.")
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        cobro_transporte_norm = df_cobros["Cobro Transporte"].fillna("").astype(str).str.strip()
        cobro_bodega_norm = df_cobros["Cobro Bodega"].fillna("").astype(str).str.strip()

        df_cobros["Tipo Cobro"] = np.select(
            [
                (cobro_transporte_norm != "") & (cobro_bodega_norm == ""),
                (cobro_transporte_norm == "") & (cobro_bodega_norm != ""),
                (cobro_transporte_norm != "") & (cobro_bodega_norm != "")
            ],
            [
                "Cobro Transporte",
                "Cobro Bodega",
                "Ambos"
            ],
            default="Sin cobro"
        )

        total_cobros = len(df_cobros)
        total_cobro_transporte = len(df_cobros[cobro_transporte_norm != ""])
        total_cobro_bodega = len(df_cobros[cobro_bodega_norm != ""])
        total_ambos = len(df_cobros[df_cobros["Tipo Cobro"] == "Ambos"])

        rechazados_periodo = len(df_filtrado[df_filtrado["Estado de la órden"] == "Rechazada"])
        pct_sobre_rechazados = (total_cobros / rechazados_periodo * 100) if rechazados_periodo else 0

        # =========================================================
        # KPI TOP
        # =========================================================
        k1, k2, k3, k4 = st.columns(4)
        with k1:
            st.markdown(
                metric_card_html("Total cobros", format_int(total_cobros), "Pedidos con cobro registrado", "metric-red"),
                unsafe_allow_html=True
            )
        with k2:
            st.markdown(
                metric_card_html("Cobro transporte", format_int(total_cobro_transporte), "Con dato en columna manual", "metric-blue"),
                unsafe_allow_html=True
            )
        with k3:
            st.markdown(
                metric_card_html("Cobro bodega", format_int(total_cobro_bodega), "Con dato en columna manual", "metric-purple"),
                unsafe_allow_html=True
            )
        with k4:
            st.markdown(
                metric_card_html("% sobre rechazados", format_pct(pct_sobre_rechazados), "Cobros vs rechazados del período", "metric-green"),
                unsafe_allow_html=True
            )

        st.markdown("---")

        # =========================================================
        # FILTROS INTERNOS TAB3
        # =========================================================
        c_f1, c_f2 = st.columns([1, 2])

        with c_f1:
            tipo_cobro_sel = st.multiselect(
                "Tipo de cobro",
                options=["Cobro Transporte", "Cobro Bodega", "Ambos"],
                default=["Cobro Transporte", "Cobro Bodega", "Ambos"],
                key="tab4_tipo_cobro"
            )

        with c_f2:
            busqueda_cobro = st.text_input(
                "Buscar por Código de Orden / Vehículo / Comuna / Cliente",
                value="",
                key="tab4_busqueda"
            )

        df_cobros_view = df_cobros.copy()

        if tipo_cobro_sel:
            df_cobros_view = df_cobros_view[df_cobros_view["Tipo Cobro"].isin(tipo_cobro_sel)]

        if busqueda_cobro.strip():
            txt = busqueda_cobro.strip().lower()
            mask_busqueda = (
                df_cobros_view["Código Orden ejemplo"].fillna("").astype(str).str.lower().str.contains(txt, na=False) |
                df_cobros_view["Código del Vehículo"].fillna("").astype(str).str.lower().str.contains(txt, na=False) |
                df_cobros_view["Comuna"].fillna("").astype(str).str.lower().str.contains(txt, na=False) |
                df_cobros_view["Código de Proveedor"].fillna("").astype(str).str.lower().str.contains(txt, na=False)
            )
            df_cobros_view = df_cobros_view[mask_busqueda]

        # =========================================================
        # GRÁFICOS
        # =========================================================
        g1, g2 = st.columns(2)

        with g1:
            st.markdown("### Cobros por tipo")
            df_tipo = (
                df_cobros_view["Tipo Cobro"]
                .value_counts()
                .reset_index()
            )
            df_tipo.columns = ["Tipo Cobro", "Cantidad"]

            if not df_tipo.empty:
                fig_tipo = px.bar(
                    df_tipo,
                    x="Tipo Cobro",
                    y="Cantidad",
                    template="plotly_dark",
                    text="Cantidad"
                )
                fig_tipo.update_layout(
                    height=380,
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(l=10, r=10, t=10, b=10),
                    xaxis_title="",
                    yaxis_title="Cantidad"
                )
                st.plotly_chart(fig_tipo, use_container_width=True)
            else:
                st.info("No hay datos para el gráfico.")

        with g2:
            st.markdown("### Cobros por cliente")
            df_cliente = (
                df_cobros_view.groupby("Código de Proveedor")
                .size()
                .reset_index(name="Cantidad")
                .sort_values("Cantidad", ascending=False)
                .head(10)
            )

            if not df_cliente.empty:
                fig_cliente = px.bar(
                    df_cliente,
                    x="Código de Proveedor",
                    y="Cantidad",
                    template="plotly_dark",
                    text="Cantidad"
                )
                fig_cliente.update_layout(
                    height=380,
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(l=10, r=10, t=10, b=10),
                    xaxis_title="",
                    yaxis_title="Cantidad"
                )
                st.plotly_chart(fig_cliente, use_container_width=True)
            else:
                st.info("No hay datos para el gráfico.")

        g3, g4 = st.columns(2)

        with g3:
            st.markdown("### Cobros por motivo")
            df_motivo = (
                df_cobros_view.groupby("Motivo")
                .size()
                .reset_index(name="Cantidad")
                .sort_values("Cantidad", ascending=False)
                .head(10)
            )

            if not df_motivo.empty:
                fig_motivo = px.bar(
                    df_motivo,
                    x="Motivo",
                    y="Cantidad",
                    template="plotly_dark",
                    text="Cantidad"
                )
                fig_motivo.update_layout(
                    height=380,
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(l=10, r=10, t=10, b=10),
                    xaxis_title="",
                    yaxis_title="Cantidad"
                )
                st.plotly_chart(fig_motivo, use_container_width=True)
            else:
                st.info("No hay datos para el gráfico.")

        with g4:
            st.markdown("### Evolución diaria de cobros")
            df_cobros_view["Fecha_plot"] = pd.to_datetime(df_cobros_view["Fecha Plan"], errors="coerce").dt.normalize()

            df_diario = (
                df_cobros_view.groupby(["Fecha_plot", "Tipo Cobro"])
                .size()
                .reset_index(name="Cantidad")
                .sort_values("Fecha_plot")
            )

            if not df_diario.empty:
                fig_diario = px.line(
                    df_diario,
                    x="Fecha_plot",
                    y="Cantidad",
                    color="Tipo Cobro",
                    markers=True,
                    template="plotly_dark"
                )
                fig_diario.update_layout(
                    height=380,
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(l=10, r=10, t=10, b=10),
                    xaxis_title="",
                    yaxis_title="Cantidad"
                )
                st.plotly_chart(fig_diario, use_container_width=True)
            else:
                st.info("No hay datos para el gráfico.")

        st.markdown("---")

        # =========================================================
        # TABLA DETALLE
        # =========================================================
        st.markdown("### Detalle de pedidos con cobro")

        cols_detalle = [
            "Fecha Plan",
            "Código Orden ejemplo",
            "Código de Proveedor",
            "Código del Vehículo",
            "Comuna",
            "Motivo",
            "Concepto",
            "Tipo Cobro",
            "Cobro Transporte",
            "Cobro Bodega",
            "Estado de la orden Final",
            "Estado Manual"
        ]
        cols_detalle = [c for c in cols_detalle if c in df_cobros_view.columns]

        df_detalle_cobros = df_cobros_view[cols_detalle].copy()

        st.dataframe(
            df_detalle_cobros.sort_values(
                by=[c for c in ["Fecha Plan", "Tipo Cobro"] if c in df_detalle_cobros.columns],
                ascending=[True, True] if len([c for c in ["Fecha Plan", "Tipo Cobro"] if c in df_detalle_cobros.columns]) == 2 else True
            ),
            use_container_width=True,
            hide_index=True
        )

        # =========================================================
        # DESCARGA
        # =========================================================
        st.download_button(
            "⬇️ Descargar detalle de cobros",
            data=to_excel_bytes(df_detalle_cobros),
            file_name=f"control_cobros_{fecha_desde.strftime('%Y%m%d')}_{fecha_hasta.strftime('%Y%m%d')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        st.markdown('</div>', unsafe_allow_html=True)

# =========================================================
# FOOTER
# =========================================================
st.markdown("---")
st.markdown("<div class='small-note'>Dashboard Cris | Control Bodega | Diseñado para operación, trazabilidad y seguimiento ejecutivo.</div>", unsafe_allow_html=True)
