"""
dashboard.py
------------
Dashboard interativo em Streamlit para visualização das
leituras de temperatura de dispositivos IoT.
"""

import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sqlalchemy import create_engine

# ─── Configuração da página ───────────────────────────────────────────────────
st.set_page_config(
    page_title="IoT Temperatura Dashboard",
    page_icon="🌡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── CSS personalizado ────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Syne:wght@400;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Syne', sans-serif;
    }
    .metric-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border: 1px solid #0f3460;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
    }
    .stMetric label { font-family: 'Space Mono', monospace; font-size: 12px; }
    h1 { font-family: 'Syne', sans-serif; font-weight: 800; }
    h2, h3 { font-family: 'Syne', sans-serif; font-weight: 700; }
</style>
""", unsafe_allow_html=True)

# ─── Conexão com banco ────────────────────────────────────────────────────────
DB_USER     = os.getenv("DB_USER",     "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "iot_senha")
DB_HOST     = os.getenv("DB_HOST",     "localhost")
DB_PORT     = os.getenv("DB_PORT",     "5432")
DB_NAME     = os.getenv("DB_NAME",     "iotdb")

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"


@st.cache_resource
def get_engine():
    return create_engine(DATABASE_URL)


@st.cache_data(ttl=300)
def load_view(view_name: str) -> pd.DataFrame:
    engine = get_engine()
    return pd.read_sql(f"SELECT * FROM {view_name}", engine)


@st.cache_data(ttl=300)
def load_raw_sample(limit: int = 5000) -> pd.DataFrame:
    engine = get_engine()
    return pd.read_sql(
        f"SELECT * FROM temperature_readings ORDER BY noted_date DESC LIMIT {limit}",
        engine,
    )


# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🌡️ IoT Pipeline")
    st.markdown("**Pipeline de Dados com IoT e Docker**")
    st.divider()
    st.markdown("### Tecnologias")
    st.markdown("- 🐍 Python + Pandas")
    st.markdown("- 🐳 Docker + PostgreSQL")
    st.markdown("- 📊 Streamlit + Plotly")
    st.divider()
    st.markdown("### Fonte dos Dados")
    st.markdown("[Kaggle – IoT Temperature Readings](https://www.kaggle.com/datasets/atulanandjha/temperature-readings-iot-devices)")

# ─── Header ───────────────────────────────────────────────────────────────────
st.title("🌡️ Dashboard de Temperaturas IoT")
st.markdown("Monitoramento de sensores de temperatura em ambientes internos e externos.")
st.divider()

# ─── KPIs ─────────────────────────────────────────────────────────────────────
try:
    df_raw = load_raw_sample()
    df_avg = load_view("avg_temp_por_dispositivo")
    df_hora = load_view("leituras_por_hora")
    df_dia = load_view("temp_max_min_por_dia")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("📡 Total de Leituras", f"{len(df_raw):,}")
    with col2:
        st.metric("🌡️ Temp. Média Geral", f"{df_raw['temperature'].mean():.1f} °C")
    with col3:
        st.metric("🔥 Temp. Máxima", f"{df_raw['temperature'].max():.1f} °C")
    with col4:
        st.metric("❄️ Temp. Mínima", f"{df_raw['temperature'].min():.1f} °C")

    st.divider()

    # ─── Gráfico 1: Média por dispositivo (View 1) ────────────────────────────
    st.subheader("📊 View 1 — Média de Temperatura por Dispositivo")
    st.caption("Agrega todas as leituras por device_id e calcula a temperatura média e total de leituras.")

    fig1 = px.bar(
        df_avg,
        x="device_id",
        y="avg_temp",
        color="out_in",
        barmode="group",
        color_discrete_map={"In": "#e94560", "Out": "#0f3460"},
        labels={"avg_temp": "Temperatura Média (°C)", "device_id": "Dispositivo", "out_in": "Local"},
        template="plotly_dark",
    )
    fig1.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_family="Syne",
    )
    st.plotly_chart(fig1, use_container_width=True)

    st.divider()

    # ─── Gráfico 2: Leituras por hora (View 2) ────────────────────────────────
    st.subheader("🕐 View 2 — Leituras e Temperatura Média por Hora do Dia")
    st.caption("Identifica padrões de uso dos sensores e variação de temperatura ao longo das 24 horas.")

    col_a, col_b = st.columns(2)
    with col_a:
        fig2a = px.line(
            df_hora, x="hora", y="contagem",
            markers=True,
            labels={"hora": "Hora do Dia", "contagem": "Nº de Leituras"},
            template="plotly_dark",
            color_discrete_sequence=["#e94560"],
        )
        fig2a.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig2a, use_container_width=True)

    with col_b:
        fig2b = px.line(
            df_hora, x="hora", y="avg_temp",
            markers=True,
            labels={"hora": "Hora do Dia", "avg_temp": "Temp. Média (°C)"},
            template="plotly_dark",
            color_discrete_sequence=["#00b4d8"],
        )
        fig2b.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig2b, use_container_width=True)

    st.divider()

    # ─── Gráfico 3: Máx/Mín por dia (View 3) ─────────────────────────────────
    st.subheader("📅 View 3 — Temperaturas Máximas, Mínimas e Médias por Dia")
    st.caption("Série temporal diária que permite identificar tendências, anomalias e sazonalidade nos dados.")

    fig3 = go.Figure()
    fig3.add_trace(go.Scatter(
        x=df_dia["data"], y=df_dia["temp_max"],
        name="Máxima", line=dict(color="#e94560", width=2),
        fill=None,
    ))
    fig3.add_trace(go.Scatter(
        x=df_dia["data"], y=df_dia["temp_media"],
        name="Média", line=dict(color="#ffd166", width=2, dash="dot"),
    ))
    fig3.add_trace(go.Scatter(
        x=df_dia["data"], y=df_dia["temp_min"],
        name="Mínima", line=dict(color="#00b4d8", width=2),
        fill="tonexty", fillcolor="rgba(14,52,96,0.3)",
    ))
    fig3.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_family="Syne",
        xaxis_title="Data",
        yaxis_title="Temperatura (°C)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    st.plotly_chart(fig3, use_container_width=True)

    st.divider()

    # ─── Amostra de dados brutos ───────────────────────────────────────────────
    with st.expander("🔍 Ver amostra dos dados brutos (últimas 100 leituras)"):
        st.dataframe(df_raw.head(100), use_container_width=True)

except Exception as e:
    st.error(f"❌ Erro ao conectar com o banco de dados: {e}")
    st.info("Certifique-se de que o container Docker PostgreSQL está rodando e que o script `ingest.py` foi executado.")
