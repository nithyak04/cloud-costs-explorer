"""Compute cost breakdown page."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import timedelta

import pandas as pd
import streamlit as st

from charts import aggregate, line_chart, sidebar_filters, stacked_bar
from data import get_compute_data

st.title("💻 Compute Cost Summary")

granularity, lookback_days = sidebar_filters("compute")

with st.sidebar:
    metric = st.selectbox("Metric", ["Cost Per Hour (CPH)", "Total Cost"], key="compute_metric")
    cloud_filter = st.selectbox("Cloud", ["All", "AWS", "GCP", "Azure"], key="compute_cloud")

df = get_compute_data()
cutoff = pd.Timestamp.now() - timedelta(days=lookback_days)
df = df[df["date"] >= cutoff]
if cloud_filter != "All":
    df = df[df["cloud"] == cloud_filter]

# KPIs
total_cost = df["cost"].sum()
avg_cph = (df["cost"].sum() / df["hours"].sum()) if df["hours"].sum() > 0 else 0
top_subcat = df.groupby("subcategory")["cost"].sum().idxmax() if not df.empty else "—"

k1, k2, k3 = st.columns(3)
k1.metric("Total Compute Spend", f"${total_cost:,.0f}")
k2.metric("Avg Cost Per Hour", f"${avg_cph:.3f}")
k3.metric("Top Subcategory", top_subcat)

st.markdown("---")

# Trend by category
agg = aggregate(df, granularity, ["date", "category", "subcategory"], {"cost": "sum", "hours": "sum"})
agg["cph"] = agg["cost"] / agg["hours"]

cat_agg = agg.groupby(["date", "category"]).agg({"cost": "sum", "hours": "sum"}).reset_index()
cat_agg["cph"] = cat_agg["cost"] / cat_agg["hours"]

y_col = "cph" if metric.startswith("Cost Per") else "cost"
y_label = "CPH ($)" if metric.startswith("Cost Per") else "Cost ($)"

st.subheader(f"{metric} by Category — {granularity}")
stacked_bar(cat_agg, "date", y_col, "category", y_label)

# Drill into a specific category
st.markdown("---")
st.subheader("Drill Down by Subcategory")
selected_cat = st.selectbox("Select Category", sorted(df["category"].unique()))

drill = agg[agg["category"] == selected_cat]
stacked_bar(drill, "date", y_col, "subcategory", y_label, title=selected_cat)

# Growth table
with st.expander("Period-over-Period Growth"):
    pivot = drill.groupby(["date", "subcategory"])[y_col].sum().unstack("subcategory").sort_index()
    pct_change = pivot.pct_change() * 100
    st.dataframe(
        pct_change.tail(8).style.format("{:+.1f}%").background_gradient(cmap="RdYlGn_r", axis=None),
        use_container_width=True,
    )
