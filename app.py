from __future__ import annotations

import io
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from risk_engine import kpis, score_risk, validate_columns

st.set_page_config(page_title="Supply Chain Risk Radar", page_icon="⚡", layout="wide")

SAMPLE = Path(__file__).with_name("sample_shipments.csv")

st.title("⚡ Supply Chain Risk Radar")
st.caption("Um radar explicável para priorizar embarques que precisam de atenção.")

with st.sidebar:
    st.header("Fonte de dados")
    uploaded = st.file_uploader("Envie um CSV de embarques", type="csv")
    st.divider()
    st.markdown("**Modo demonstração**")
    st.caption("Use o dataset sintético incluído no projeto ou carregue seus próprios dados anonimizados.")

frame = pd.read_csv(uploaded) if uploaded else pd.read_csv(SAMPLE)
missing = validate_columns(frame)
if missing:
    st.error("Colunas obrigatórias ausentes: " + ", ".join(missing))
    st.stop()

scored = score_risk(frame)
with st.sidebar:
    bands = st.multiselect("Faixa de risco", ["Baixo", "Médio", "Alto"], default=["Baixo", "Médio", "Alto"])
    statuses = st.multiselect("Status", sorted(scored["status"].unique()), default=sorted(scored["status"].unique()))
filtered = scored[scored["risk_band"].isin(bands) & scored["status"].isin(statuses)].copy()
metrics = kpis(filtered)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Embarques", metrics["shipments"])
c2.metric("No prazo", f"{metrics['on_time_rate']:.1f}%")
c3.metric("Alto risco", metrics["high_risk"])
c4.metric("Risco médio", f"{metrics['avg_risk']:.1f}/100")

left, right = st.columns((1, 1))
with left:
    st.subheader("Mapa de prioridade")
    fig = px.scatter(
        filtered, x="distance_km", y="delay_days", color="risk_band", size="risk_score",
        hover_name="shipment_id", hover_data=["origin", "destination", "status"],
        color_discrete_map={"Baixo": "#22c55e", "Médio": "#f59e0b", "Alto": "#ef4444"},
        labels={"distance_km": "Distância (km)", "delay_days": "Atraso (dias)", "risk_band": "Risco"},
    )
    fig.update_layout(height=380, margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("Distribuição de risco")
    counts = filtered["risk_band"].value_counts().reindex(["Baixo", "Médio", "Alto"], fill_value=0).reset_index()
    counts.columns = ["Faixa", "Embarques"]
    fig2 = px.bar(counts, x="Faixa", y="Embarques", color="Faixa", color_discrete_map={"Baixo": "#22c55e", "Médio": "#f59e0b", "Alto": "#ef4444"})
    fig2.update_layout(height=380, showlegend=False, margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig2, use_container_width=True)

st.subheader("Fila de ação")
visible = filtered.sort_values(["risk_score", "delay_days"], ascending=False)
columns = ["shipment_id", "origin", "destination", "status", "delay_days", "temperature_excursion", "risk_score", "risk_band"]
st.dataframe(visible[columns], use_container_width=True, hide_index=True)

csv = visible.to_csv(index=False).encode("utf-8")
st.download_button("Baixar fila filtrada (CSV)", data=csv, file_name="risk_radar_queue.csv", mime="text/csv")

with st.expander("Como o score funciona"):
    st.markdown("""
    O score é deliberadamente transparente: atraso contribui com 12 pontos por dia,
    excursão de temperatura adiciona 25 pontos, status atrasado adiciona 20 pontos
    e rotas acima de 800 km adicionam 8 pontos. O resultado é limitado a 100.
    """)
