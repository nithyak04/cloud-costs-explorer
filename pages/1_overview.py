"""Top-level spend overview across all resource types."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import timedelta

import pandas as pd
import plotly.express as px
import streamlit as st

from charts import PALETTE, aggregate, sidebar_filters
from data import get_compute_data, get_network_data, get_storage_data

st.title("☁️ Spend Overview")

granularity, lookback_days = sidebar_filters("overview")

compute = get_compute_data()
storage = get_storage_data()
network = get_network_data()

cutoff = pd.Timestamp.now() - timedelta(days=lookback_days)
compute = compute[compute["date"] >= cutoff]
storage = storage[storage["date"] >= cutoff]
network = network[network["date"] >= cutoff]

compute_agg = aggregate(compute, granularity, ["date"], {"cost": "sum"})
compute_agg["resource"] = "Compute"
storage_agg = aggregate(storage, granularity, ["date"], {"cost": "sum"})
storage_agg["resource"] = "Storage"
network_agg = aggregate(network, granularity, ["date"], {"cost": "sum"})
network_agg["resource"] = "Network"

combined = pd.concat([compute_agg, storage_agg, network_agg])

# KPI row
c1, c2, c3, c4 = st.columns(4)
total = combined["cost"].sum()
compute_total = compute["cost"].sum()
storage_total = storage["cost"].sum()
network_total = network["cost"].sum()

c1.metric("Total Spend", f"${total:,.0f}")
c2.metric("Compute", f"${compute_total:,.0f}", f"{compute_total/total*100:.1f}%")
c3.metric("Storage", f"${storage_total:,.0f}", f"{storage_total/total*100:.1f}%")
c4.metric("Network", f"${network_total:,.0f}", f"{network_total/total*100:.1f}%")

st.markdown("---")

fig = px.bar(
    combined,
    x="date",
    y="cost",
    color="resource",
    color_discrete_sequence=PALETTE,
    labels={"cost": "Cost ($)", "date": "Date", "resource": "Resource"},
    title=f"Total Cloud Spend — {granularity}",
)
fig.update_layout(height=450, legend=dict(orientation="h", yanchor="bottom", y=1.02))
st.plotly_chart(fig, use_container_width=True)

# Cloud breakdown
st.subheader("Spend by Cloud Provider")
clouds_compute = aggregate(compute, granularity, ["date", "cloud"], {"cost": "sum"})
clouds_storage = aggregate(storage, granularity, ["date", "cloud"], {"cost": "sum"})
clouds_network = aggregate(network, granularity, ["date", "cloud"], {"cost": "sum"})
cloud_combined = pd.concat([clouds_compute, clouds_storage, clouds_network])
cloud_combined = cloud_combined.groupby(["date", "cloud"])["cost"].sum().reset_index()

fig2 = px.line(
    cloud_combined,
    x="date",
    y="cost",
    color="cloud",
    color_discrete_sequence=PALETTE,
    labels={"cost": "Cost ($)", "date": "Date", "cloud": "Cloud"},
)
fig2.update_layout(height=380, legend=dict(orientation="h", yanchor="bottom", y=1.02))
st.plotly_chart(fig2, use_container_width=True)
