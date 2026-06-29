"""Shared chart helpers."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

PALETTE = px.colors.qualitative.Set2


def stacked_bar(df: pd.DataFrame, x: str, y: str, color: str, y_label: str, title: str = "") -> None:
    fig = px.bar(
        df,
        x=x,
        y=y,
        color=color,
        color_discrete_sequence=PALETTE,
        labels={y: y_label, x: "Date", color: color.replace("_", " ").title()},
        title=title,
    )
    fig.update_layout(height=420, legend=dict(orientation="h", yanchor="bottom", y=1.02))
    st.plotly_chart(fig, use_container_width=True)


def line_chart(df: pd.DataFrame, x: str, y: str, color: str, y_label: str, target: float | None = None, title: str = "") -> None:
    fig = px.line(
        df,
        x=x,
        y=y,
        color=color,
        color_discrete_sequence=PALETTE,
        labels={y: y_label, x: "Date", color: color.replace("_", " ").title()},
        title=title,
    )
    if target is not None:
        fig.add_hline(y=target, line_dash="dash", line_color="red",
                      annotation_text=f"Target ${target:.2f}", annotation_position="top right")
    fig.update_layout(height=420, legend=dict(orientation="h", yanchor="bottom", y=1.02))
    st.plotly_chart(fig, use_container_width=True)


def aggregate(df: pd.DataFrame, granularity: str, group_cols: list[str], agg_cols: dict) -> pd.DataFrame:
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    period_map = {"Daily": "D", "Weekly": "W", "Monthly": "M", "Quarterly": "Q"}
    freq = period_map.get(granularity, "D")
    df["date"] = df["date"].dt.to_period(freq).dt.start_time
    return df.groupby(group_cols).agg(agg_cols).reset_index()


def sidebar_filters(key_prefix: str) -> tuple[str, int]:
    with st.sidebar:
        st.markdown("### Filters")
        granularity = st.selectbox(
            "Granularity",
            ["Monthly", "Quarterly", "Weekly", "Daily"],
            key=f"{key_prefix}_gran",
        )
        unit_map = {"Daily": ("days", 540), "Weekly": ("weeks", 77), "Monthly": ("months", 18), "Quarterly": ("quarters", 6)}
        unit, max_val = unit_map[granularity]
        lookback = st.slider(f"Lookback ({unit})", 1, max_val, max_val // 2, key=f"{key_prefix}_lb")
        days_map = {"Daily": 1, "Weekly": 7, "Monthly": 30, "Quarterly": 90}
        lookback_days = lookback * days_map[granularity]
    return granularity, lookback_days
