"""Forecast & cost optimization opportunities page."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import datetime

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from charts import PALETTE
from data import CLOUDS, REGIONS

# Targets (from the team's internal benchmarks I observed)
TARGET_CPH = 2.45
TARGET_CPT = 15.80
TARGET_CPTT = 8.25

st.title("📈 Forecast & Opportunities")

col_desc, col_targets = st.columns([2, 1])
with col_desc:
    st.markdown(
        """
        Model **one-time or recurring scenarios** (savings initiatives, new workloads, contracts)
        and see their projected impact on unit cost metrics:
        **CPH** (compute), **CPT** (storage), and **CPTT** (network).
        """
    )
with col_targets:
    st.metric("🎯 Target CPH", f"${TARGET_CPH}")
    st.metric("🎯 Target CPT", f"${TARGET_CPT}")
    st.metric("🎯 Target CPTT", f"${TARGET_CPTT}")


# ----------------------------------------------------------------------------- #
# Forecast data
@st.cache_data
def get_forecast_data() -> pd.DataFrame:
    np.random.seed(42)
    today = pd.Timestamp.now().normalize()
    months = pd.date_range(start=today.replace(day=1), periods=13, freq="MS")  # MS is valid for date_range
    rows = []
    for month in months:
        i = (month.year - today.year) * 12 + (month.month - today.month)
        trend = 1 + 0.015 * i
        seasonal = 1 + 0.12 * np.sin(2 * np.pi * month.month / 12)
        for cloud in CLOUDS:
            for region in REGIONS:
                hours = np.random.uniform(8000, 20000)
                compute_cost = hours * np.random.uniform(2.35, 2.65) * trend * seasonal
                tb = np.random.uniform(200, 800)
                storage_cost = tb * np.random.uniform(14.5, 17.0) * trend * seasonal
                tb_xfer = np.random.uniform(500, 2000)
                network_cost = tb_xfer * np.random.uniform(7.5, 9.2) * trend * seasonal
                rows.append({
                    "month": month,
                    "cloud": cloud,
                    "region": region,
                    "compute_cost": compute_cost,
                    "compute_hours": hours,
                    "storage_cost": storage_cost,
                    "storage_tb": tb,
                    "network_cost": network_cost,
                    "network_tb_transferred": tb_xfer,
                })
    return pd.DataFrame(rows)


forecast_df = get_forecast_data()
month_strs = [m.strftime("%Y-%m") for m in sorted(forecast_df["month"].unique())]

# ----------------------------------------------------------------------------- #
# Scenario builder
st.markdown("---")
st.subheader("✏️ Scenario Builder")
st.info("Add savings or cost adjustments. Negative amounts = savings.")

if "scenarios" not in st.session_state:
    st.session_state.scenarios = []

with st.form("add_scenario"):
    sc1, sc2, sc3 = st.columns(3)
    svc = sc1.selectbox("Service", ["Compute", "Storage", "Network"])
    cloud = sc2.selectbox("Cloud", ["All"] + CLOUDS)
    amount = sc3.number_input("Monthly $ Adjustment", step=500.0, help="Use negative for savings")
    start_m = st.selectbox("Start Month", month_strs, index=0)
    end_m = st.selectbox("End Month", month_strs, index=len(month_strs) - 1)
    label = st.text_input("Label (optional)", placeholder="e.g. Reserved instance discount")
    submitted = st.form_submit_button("Add Scenario")
    if submitted and amount != 0:
        st.session_state.scenarios.append({
            "label": label or f"{svc} adjustment",
            "service": svc,
            "cloud": cloud,
            "amount": amount,
            "start": start_m,
            "end": end_m,
        })
        st.success("Scenario added.")
        st.rerun()

if st.session_state.scenarios:
    sc_df = pd.DataFrame(st.session_state.scenarios)
    st.dataframe(sc_df, use_container_width=True, hide_index=True)
    if st.button("Clear All Scenarios"):
        st.session_state.scenarios = []
        st.rerun()

# ----------------------------------------------------------------------------- #
# Apply scenarios
cloud_filter = st.selectbox("Filter by Cloud", ["All"] + CLOUDS)
fdf = forecast_df.copy()
if cloud_filter != "All":
    fdf = fdf[fdf["cloud"] == cloud_filter]

monthly = fdf.groupby("month").agg(
    compute_cost=("compute_cost", "sum"),
    compute_hours=("compute_hours", "sum"),
    storage_cost=("storage_cost", "sum"),
    storage_tb=("storage_tb", "sum"),
    network_cost=("network_cost", "sum"),
    network_tb_transferred=("network_tb_transferred", "sum"),
).reset_index().sort_values("month")

monthly["month_str"] = monthly["month"].dt.strftime("%Y-%m")

for sc in st.session_state.scenarios:
    mask = (monthly["month_str"] >= sc["start"]) & (monthly["month_str"] <= sc["end"])
    col_map = {"Compute": "compute_cost", "Storage": "storage_cost", "Network": "network_cost"}
    monthly.loc[mask, col_map[sc["service"]]] += sc["amount"]

monthly["cph"] = monthly["compute_cost"] / monthly["compute_hours"]
monthly["cpt"] = monthly["storage_cost"] / monthly["storage_tb"]
monthly["cptt"] = monthly["network_cost"] / monthly["network_tb_transferred"]

# ----------------------------------------------------------------------------- #
# Charts
st.markdown("---")
c1, c2, c3 = st.columns(3)

def metric_chart(data, x, y, target, title, color):
    fig = px.line(data, x=x, y=y, title=title, color_discrete_sequence=[color])
    fig.add_hline(y=target, line_dash="dash", line_color="red",
                  annotation_text=f"Target ${target}", annotation_position="top right")
    fig.update_layout(height=350, showlegend=False)
    return fig

with c1:
    st.subheader("CPH — Compute")
    st.plotly_chart(metric_chart(monthly, "month_str", "cph", TARGET_CPH, "Cost Per Hour", PALETTE[0]), use_container_width=True)

with c2:
    st.subheader("CPT — Storage")
    st.plotly_chart(metric_chart(monthly, "month_str", "cpt", TARGET_CPT, "Cost Per TB", PALETTE[1]), use_container_width=True)

with c3:
    st.subheader("CPTT — Network")
    st.plotly_chart(metric_chart(monthly, "month_str", "cptt", TARGET_CPTT, "Cost Per Transferred TB", PALETTE[2]), use_container_width=True)

# Total cost waterfall
st.markdown("---")
st.subheader("Projected Total Monthly Spend")
monthly["total_cost"] = monthly["compute_cost"] + monthly["storage_cost"] + monthly["network_cost"]

fig_total = px.bar(
    monthly,
    x="month_str",
    y=["compute_cost", "storage_cost", "network_cost"],
    labels={"value": "Cost ($)", "month_str": "Month", "variable": "Service"},
    color_discrete_sequence=PALETTE,
)
fig_total.update_layout(height=400, legend=dict(orientation="h", yanchor="bottom", y=1.02))
st.plotly_chart(fig_total, use_container_width=True)
