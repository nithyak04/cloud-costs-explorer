"""Network cost breakdown page."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import timedelta

import pandas as pd
import streamlit as st

from charts import aggregate, sidebar_filters, stacked_bar
from data import get_network_data

st.title("🌐 Network Cost Summary")

granularity, lookback_days = sidebar_filters("network")

with st.sidebar:
    metric = st.selectbox("Metric", ["Cost Per Transferred TB (CPTT)", "Total Cost"], key="network_metric")
    cloud_filter = st.selectbox("Cloud", ["All", "AWS", "GCP", "Azure"], key="network_cloud")

df = get_network_data()
cutoff = pd.Timestamp.now() - timedelta(days=lookback_days)
df = df[df["date"] >= cutoff]
if cloud_filter != "All":
    df = df[df["cloud"] == cloud_filter]

total_cost = df["cost"].sum()
avg_cptt = (df["cost"].sum() / df["tb_transferred"].sum()) if df["tb_transferred"].sum() > 0 else 0
top_subcat = df.groupby("subcategory")["cost"].sum().idxmax() if not df.empty else "—"

k1, k2, k3 = st.columns(3)
k1.metric("Total Network Spend", f"${total_cost:,.0f}")
k2.metric("Avg Cost Per Transferred TB", f"${avg_cptt:.2f}")
k3.metric("Top Subcategory", top_subcat)

st.markdown("---")

agg = aggregate(df, granularity, ["date", "category", "subcategory"], {"cost": "sum", "tb_transferred": "sum"})
agg["cptt"] = agg["cost"] / agg["tb_transferred"]

cat_agg = agg.groupby(["date", "category"]).agg({"cost": "sum", "tb_transferred": "sum"}).reset_index()
cat_agg["cptt"] = cat_agg["cost"] / cat_agg["tb_transferred"]

y_col = "cptt" if metric.startswith("Cost Per") else "cost"
y_label = "CPTT ($)" if metric.startswith("Cost Per") else "Cost ($)"

st.subheader(f"{metric} by Category — {granularity}")
stacked_bar(cat_agg, "date", y_col, "category", y_label)

st.markdown("---")
st.subheader("Drill Down by Subcategory")
selected_cat = st.selectbox("Select Category", sorted(df["category"].unique()))

drill = agg[agg["category"] == selected_cat]
stacked_bar(drill, "date", y_col, "subcategory", y_label, title=selected_cat)

with st.expander("Period-over-Period Growth"):
    pivot = drill.groupby(["date", "subcategory"])[y_col].sum().unstack("subcategory").sort_index()
    pct_change = pivot.pct_change() * 100
    st.dataframe(
        pct_change.tail(8).style.format("{:+.1f}%").background_gradient(cmap="RdYlGn_r", axis=None),
        use_container_width=True,
    )
