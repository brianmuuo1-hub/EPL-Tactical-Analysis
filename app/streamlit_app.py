"""Streamlit tactical/opposition analysis dashboard."""
from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "processed"

st.set_page_config(page_title="EPL Tactical Analysis", layout="wide")
st.title("EPL 2015/16 Tactical & Opposition Analysis")

@st.cache_data
def load_data():
    tactics = pd.read_csv(OUT / "team_tactics.csv", encoding="utf-8-sig")
    return tactics

tactics = load_data()

# Header metrics
col1, col2, col3, col4 = st.columns(4)
col1.metric("Teams profiled", len(tactics))
col2.metric("Most direct (long balls)", tactics.loc[tactics["avg_long_ball_pct"].idxmax(), "team"])
col3.metric("Highest xG/game", f"{tactics['avg_xg'].max():.2f}")
col4.metric("Most pressing", tactics.loc[tactics["avg_pressures"].idxmax(), "team"])

# Tactical style scatter: passes vs pressures, bubble by xG
st.subheader("Team tactical styles: possession vs pressing")
fig = px.scatter(
    tactics, x="avg_passes", y="avg_pressures", size="avg_xg", color="team",
    hover_name="team", hover_data=["pass_completion", "avg_long_ball_pct", "avg_xg"],
    labels={"avg_passes": "Avg passes per match", "avg_pressures": "Avg pressures per match", "avg_xg": "Avg xG", "team": "Team"},
    title="Possession-oriented (right) vs pressing (top) — bubble size = attacking threat (xG)"
)
st.plotly_chart(fig, use_container_width=True)

# Full season table
st.subheader("Season team tactical profiles")
st.dataframe(tactics.sort_values("avg_xg", ascending=False), use_container_width=True)

# Style rankings
st.subheader("Style extremes")
st.markdown("**Most direct (long ball %):**")
direct = tactics.sort_values("avg_long_ball_pct", ascending=False).head(5)
st.dataframe(direct[["team", "avg_long_ball_pct", "avg_passes", "pass_completion"]], use_container_width=True)

st.markdown("**Most possession-based (pass completion %):**")
poss = tactics.sort_values("pass_completion", ascending=False).head(5)
st.dataframe(poss[["team", "pass_completion", "avg_passes", "avg_xg"]], use_container_width=True)
