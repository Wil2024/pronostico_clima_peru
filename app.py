import streamlit as st
import pandas as pd
import requests
import plotly.graph_objects as go
from datetime import datetime
import pytz

# --- 1. CONFIGURACIÓN INICIAL ---
st.set_page_config(
    page_title="PeruRain IA", 
    page_icon="🇵🇪", 
    layout="wide"
)

# --- 2. ESTILOS CSS (MODO DARK PRO) ---
st.markdown("""
    <style>
    /* Fondo Oscuro Profesional */
    .stApp { background-color: #1e2130; color: #e0e0e0; }
    
    /* Métricas */
    div[data-testid="stMetric"] {
        background-color: #2b2f42;
        border: 1px solid #4a4e69;
        padding: 10px;
        border-radius: 8px;
    }
    div[data-testid="stMetricLabel"] { color: #b0b3c5; }
    div[data-testid="stMetricValue"] { color: #ffffff; }
    
    /* Tablas de Leyenda */
    .leyenda-box {
        background-color: #2b2f42;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #4a4e69;
        margin-top: 10px;
    }
    h3, h4 { color: white !important; }
    </style>
    """, unsafe_allow_html=True)

# --- 3. BASE DE DATOS GEOGRÁFICA (COMPLETA) ---
UBICACIONES = {
    "Amazonas": {"Chachapoyas": {"lat": -6.2317, "lon": -77.8690}, "Bagua": {"lat": -5.6385, "lon": -78.5313}, "Utcubamba": {"lat": -5.8564, "lon": -78.4447}, "Condorcanqui": {"lat": -4.5886, "lon": -77.8961}},
    "Áncash": {"Huaraz": {"lat": -9.5278, "lon": -77.5278}, "Chimbote": {"lat": -9.0853, "lon": -78.5783}, "Caraz": {"lat": -9.0483, "lon": -77.8108}, "Huari": {"lat": -9.3333, "lon": -77.1667}, "Casma": {"lat": -9.4714, "lon": -78.3047}},
    "Apurímac (Completo)": {
        "Abancay": {"lat": -13.6339, "lon": -72.8814}, "Andahuaylas": {"lat": -13.6556, "lon": -73.3881}, 
        "Antabamba": {"lat": -14.3667, "lon": -72.8833}, "Aymaraes(Chalhuanca)": {"lat": -14.2954, "lon": -73.2443}, "Aymaraes(Santa Rosa)": {"lat": -13.9942, "lon": -73.1722}, 
        "Cotabambas": {"lat": -13.9317, "lon": -72.1761}, "Chincheros": {"lat": -13.5181, "lon": -73.7225}, 
        "Grau": {"lat": -14.1033, "lon": -72.7056}
    },
    "Arequipa": {"Arequipa": {"lat": -16.4090, "lon": -71.5375}, "Camaná": {"lat": -16.6231, "lon": -72.7111}, "Caylloma": {"lat": -15.6383, "lon": -71.6011}, "Islay": {"lat": -17.0236, "lon": -72.0147}, "Castilla": {"lat": -16.0825, "lon": -72.4842}},
    "Ayacucho": {"Huamanga": {"lat": -13.1588, "lon": -74.2239}, "Huanta": {"lat": -12.9333, "lon": -74.2500}, "Lucanas": {"lat": -14.6939, "lon": -74.1236}, "Parinacochas": {"lat": -15.0167, "lon": -73.7833}},
    "Cajamarca": {"Cajamarca": {"lat": -7.1638, "lon": -78.5003}, "Jaén": {"lat": -5.7000, "lon": -78.8000}, "Chota": {"lat": -6.5564, "lon": -78.6533}, "Cutervo": {"lat": -6.3761, "lon": -78.8203}},
    "Cusco (Completo)": {
        "Cusco": {"lat": -13.5320, "lon": -71.9675}, "Acomayo": {"lat": -13.9167, "lon": -71.6833}, 
        "Anta": {"lat": -13.4617, "lon": -72.1469}, "Calca": {"lat": -13.3333, "lon": -71.9500}, 
        "Canas": {"lat": -14.2167, "lon": -71.4333}, "Canchis": {"lat": -14.2833, "lon": -71.2261}, 
        "Chumbivilcas": {"lat": -14.4500, "lon": -72.0833}, "Espinar": {"lat": -14.7933, "lon": -71.4111}, 
        "La Convención": {"lat": -12.8633, "lon": -72.6953}, "Paruro": {"lat": -13.7633, "lon": -71.8450}, 
        "Paucartambo": {"lat": -13.3167, "lon": -71.5939}, "Quispicanchi": {"lat": -13.6833, "lon": -71.6219}, 
        "Urubamba": {"lat": -13.3060, "lon": -72.1158}
    },
    "Huancavelica": {"Huancavelica": {"lat": -12.7861, "lon": -74.9769}, "Tayacaja": {"lat": -12.3833, "lon": -74.9167}},
    "Huánuco": {"Huánuco": {"lat": -9.9306, "lon": -76.2422}, "Tingo María": {"lat": -9.2952, "lon": -75.9963}},
    "Ica": {"Ica": {"lat": -14.0678, "lon": -75.7286}, "Pisco": {"lat": -13.7103, "lon": -76.2053}, "Nazca": {"lat": -14.8289, "lon": -74.9436}},
    "Junín": {"Huancayo": {"lat": -12.0651, "lon": -75.2049}, "Satipo": {"lat": -11.2522, "lon": -74.6386}, "Chanchamayo": {"lat": -11.0561, "lon": -75.3300}},
    "La Libertad": {"Trujillo": {"lat": -8.1160, "lon": -79.0300}, "Huamachuco": {"lat": -7.8130, "lon": -78.0514}},
    "Lambayeque": {"Chiclayo": {"lat": -6.7714, "lon": -79.8409}, "Lambayeque": {"lat": -6.7011, "lon": -79.9064}},
    "Lima": {"Lima Metro": {"lat": -12.0464, "lon": -77.0428}, "Cañete": {"lat": -13.0768, "lon": -76.3888}, "Huaura": {"lat": -11.1067, "lon": -77.6050}, "Huarochirí": {"lat": -11.8333, "lon": -76.3833}},
    "Loreto": {"Iquitos": {"lat": -3.7437, "lon": -73.2516}, "Yurimaguas": {"lat": -5.9018, "lon": -76.1223}},
    "Madre de Dios": {"Pto Maldonado": {"lat": -12.5909, "lon": -69.1888}, "Manu": {"lat": -12.2667, "lon": -70.9167}},
    "Moquegua": {"Moquegua": {"lat": -17.1983, "lon": -70.9357}, "Ilo": {"lat": -17.6394, "lon": -71.3375}},
    "Pasco": {"Cerro de Pasco": {"lat": -10.6833, "lon": -76.2667}, "Oxapampa": {"lat": -10.5775, "lon": -75.4017}},
    "Piura": {"Piura": {"lat": -5.1945, "lon": -80.6328}, "Talara": {"lat": -4.5772, "lon": -81.2719}, "Sullana": {"lat": -4.9039, "lon": -80.6853}},
    "Puno": {"Puno": {"lat": -15.8402, "lon": -70.0219}, "Juliaca": {"lat": -15.4966, "lon": -70.1302}},
    "San Martín": {"Moyobamba": {"lat": -6.0342, "lon": -76.9717}, "Tarapoto": {"lat": -6.4912, "lon": -76.3629}},
    "Tacna": {"Tacna": {"lat": -18.0146, "lon": -70.2536}},
    "Tumbes": {"Tumbes": {"lat": -3.5669, "lon": -80.4515}},
    "Ucayali": {"Pucallpa": {"lat": -8.3791, "lon": -74.5539}}
}

# --- 4. FUNCIÓN API ---

# --- NUEVA FUNCIÓN: TRADUCTOR DE CÓDIGOS CLIMÁTICOS ---
def get_clima_description(code):
    if code == 0: return "☀️ Despejado"
    if code in [1, 2, 3]: return "⛅ Nublado"
    if code in [45, 48]: return "🌫️ Niebla"
    if code in [51, 53, 55]: return "🌦️ Llovizna"
    if code in [61, 63, 65]: return "🌧️ Lluvia"
    if code in [80, 81, 82]: return "🌧️ Chubascos"
    if code in [95, 96, 99]: return "⛈️ Tormenta"
    return "❓ Desconocido"

def obtener_pronostico(lat, lon):
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": lat, "longitude": lon,
            "hourly": "precipitation_probability,rain,temperature_2m,relative_humidity_2m,weathercode",
            "timezone": "America/Lima", "forecast_days": 3
        }
        r = requests.get(url, params=params)
        data = r.json()
        hourly = data['hourly']
        return pd.DataFrame({
            "Fecha": pd.to_datetime(hourly['time']),
            "Lluvia (mm)": hourly['rain'],
            "Probabilidad (%)": hourly['precipitation_probability'],
            "Temp (°C)": hourly['temperature_2m'],
            "Humedad (%)": hourly['relative_humidity_2m'],
	    "CodigoClima": hourly['weathercode']
        })
    except:
        return pd.DataFrame()

# --- 5. INTERFAZ ---
col1, col2 = st.columns([4, 1])
with col1:
    st.title("🇵🇪 PeruRain AI")
    st.markdown("**Monitor Meteorológico Experto** | Modo Visibilidad Nocturna")
with col2:
    st.write("")
    if st.button('🔄 ACTUALIZAR', type="primary", use_container_width=True):
        st.rerun()

st.divider()

# Selectores
c1, c2 = st.columns(2)
with c1: dep = st.selectbox("Departamento:", list(UBICACIONES.keys()))
with c2: prov = st.selectbox("Provincia:", list(UBICACIONES[dep].keys()))

# Proceso
coords = UBICACIONES[dep][prov]
df = obtener_pronostico(coords['lat'], coords['lon'])

if not df.empty:
    tz_peru = pytz.timezone('America/Lima')
    ahora = datetime.now(tz_peru).replace(tzinfo=None)
    df = df[df['Fecha'] >= ahora]
    current = df.iloc[0]
    
    # Semáforo KPI
    prob = current['Probabilidad (%)']
    mm = current['Lluvia (mm)']
    if prob < 30: icon, txt = "🟢", "Bajo"
    elif 30 <= prob < 70: icon, txt = "🟡", "Medio"
    else: icon, txt = "🔴", "Alto"
    if mm > 2.0: icon, txt = "🔴", "ALERTA"

    # --- LOGICA NUEVA PARA MOSTRAR CLIMA ---
    clima_actual_txt = get_clima_description(current['CodigoClima'])

    st.markdown("##### ⏱️ Condiciones Hora Actual") # Etiqueta explicativa
    
    # Cambiamos de 4 a 5 columnas
    k1, k2, k3, k4, k5 = st.columns(5)
    
    k1.metric("☀️ Cielo", f"{clima_actual_txt}") # Nueva columna
    k2.metric("🌡️ Temp", f"{current['Temp (°C)']}°C")
    k3.metric("💧 Humedad", f"{current['Humedad (%)']}%")
    k4.metric("🌧️ Vol. Lluvia", f"{current['Lluvia (mm)']} mm")
    k5.metric("⚠️ Riesgo", f"{icon} {txt}")

    # --- GRÁFICO CENTRAL ---
    st.subheader(f"Análisis Gráfico: {prov}")
    
    fig = go.Figure()
    
    # 1. BARRAS (Volumen)
    fig.add_trace(go.Bar(
        x=df['Fecha'], y=df['Lluvia (mm)'],
        name='Volumen Lluvia (mm)',
        marker_color='#00d2ff', # Cian Neón
        opacity=0.7, yaxis='y'
    ))

    # 2. LÍNEA (Probabilidad)
    fig.add_trace(go.Scatter(
        x=df['Fecha'], y=df['Probabilidad (%)'],
        name='Probabilidad (%)',
        line=dict(color='#ff6b6b', width=3, shape='spline'),
        yaxis='y2'
    ))

    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        yaxis=dict(
            title='Volumen de Agua (mm)', range=[0, max(5, df['Lluvia (mm)'].max()+1)],
            gridcolor='#444', title_font=dict(color='#00d2ff'), tickfont=dict(color='#b0b3c5')
        ),
        yaxis2=dict(
            title='Probabilidad (%)', overlaying='y', side='right', range=[0, 100],
            title_font=dict(color='#ff6b6b'), tickfont=dict(color='#b0b3c5')
        ),
        xaxis=dict(title='Hora', gridcolor='#444', title_font=dict(color='white'), tickfont=dict(color='#b0b3c5')),
        legend=dict(orientation="h", y=1.1, font=dict(color='white')),
        hovermode="x unified", height=450
    )
    st.plotly_chart(fig, use_container_width=True)

    # --- LEYENDA TÉCNICA DETALLADA (SOLICITADA) ---
    st.markdown("### 📚 Guía de Interpretación del Gráfico")
    
    col_ley1, col_ley2 = st.columns(2)

    with col_ley1:
        st.markdown("""
        <div class="leyenda-box">
            <h4 style="color: #00d2ff; margin:0;">📊 Barras Azules</h4>
            <p style="margin:0; font-size:14px; color:#b0b3c5;">Representa: <b>Intensidad de lluvia (mm)</b></p>
            <hr style="border-color:#4a4e69;">
            <ul style="list-style-type: none; padding: 0; margin: 0; color:white;">
                <li>🟦 <b>0.1 - 2.0 mm:</b> Llovizna / Garúa (Suelo mojado)</li>
                <li>🟦 <b>2.1 - 10.0 mm:</b> Lluvia Moderada (Uso de paraguas)</li>
                <li>🟦 <b>> 10.0 mm:</b> ⚠️ Lluvia Fuerte / Torrencial (Riesgo aniego)</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    with col_ley2:
        st.markdown("""
        <div class="leyenda-box">
            <h4 style="color: #ff6b6b; margin:0;">📈 Curva Roja</h4>
            <p style="margin:0; font-size:14px; color:#b0b3c5;">Representa: <b>Probabilidad de ocurrencia (%)</b></p>
            <hr style="border-color:#4a4e69;">
            <ul style="list-style-type: none; padding: 0; margin: 0; color:white;">
                <li>📉 <b>0% - 30%:</b> Baja probabilidad (Cielo mayormente seco)</li>
                <li>➖ <b>30% - 70%:</b> Probabilidad Media (Posible lluvia)</li>
                <li>📈 <b>> 70%:</b> Alta probabilidad (Casi seguro que llueve)</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

else:
    st.error("Error de conexión satelital.")