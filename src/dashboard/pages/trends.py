"""Trends page for the Apple Health dashboard."""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

from src.analysis.trends import analyze_trends

DATA_DIR = Path("data")

SKIP_FILES = {"workouts", "activity_summary"}


def _display_name(name: str) -> str:
    """Convert snake_case metric name to Title Case."""
    return name.replace("_", " ").title()


def _available_metrics() -> list[str]:
    """Return sorted list of available metric names."""
    if not DATA_DIR.exists():
        return []
    names = []
    for f in sorted(DATA_DIR.glob("*.parquet")):
        if f.stem not in SKIP_FILES:
            names.append(f.stem)
    return names


def render() -> None:
    """Render the Trends page."""
    import pandas as pd

    st.header("Trends")

    metrics = _available_metrics()
    if not metrics:
        st.warning("No metric data found.")
        return

    # Controls
    selected = st.selectbox(
        "Select Metric",
        metrics,
        format_func=_display_name,
    )

    col_start, col_end = st.columns(2)
    with col_start:
        start_date = st.date_input("Start Date", value=date.today() - timedelta(days=90))
    with col_end:
        end_date = st.date_input("End Date", value=date.today())

    # Load and analyse
    df = pd.read_parquet(DATA_DIR / f"{selected}.parquet")
    result = analyze_trends(df, str(start_date), str(end_date))
    summary = result["summary"]
    daily = result["daily"]
    weekly = result["weekly"]
    monthly = result["monthly"]

    # Summary stats row
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        val = summary.get("current_value")
        st.metric("Current Avg", f"{val:.2f}" if val is not None else "N/A")
    with c2:
        direction = summary.get("trend_direction", "N/A")
        st.metric("Trend Direction", direction.capitalize() if direction else "N/A")
    with c3:
        mn = summary.get("min_value")
        st.metric("Min", f"{mn:.2f}" if mn is not None else "N/A")
    with c4:
        mx = summary.get("max_value")
        st.metric("Max", f"{mx:.2f}" if mx is not None else "N/A")

    # Main chart
    if not daily.empty and "timestamp" in daily.columns:
        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=daily["timestamp"],
                y=daily["mean"],
                mode="lines",
                name="Daily Mean",
                line=dict(color="#1f77b4"),
            )
        )
        if "rolling_7d" in daily.columns:
            fig.add_trace(
                go.Scatter(
                    x=daily["timestamp"],
                    y=daily["rolling_7d"],
                    mode="lines",
                    name="7-Day Rolling Avg",
                    line=dict(color="#ff7f0e", dash="dash"),
                )
            )
        if "rolling_30d" in daily.columns:
            fig.add_trace(
                go.Scatter(
                    x=daily["timestamp"],
                    y=daily["rolling_30d"],
                    mode="lines",
                    name="30-Day Rolling Avg",
                    line=dict(color="#2ca02c", dash="dot"),
                )
            )
        fig.update_layout(
            title=f"{_display_name(selected)} - Daily Trend",
            xaxis_title="Date",
            yaxis_title="Value",
            height=450,
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No daily data available for the selected range.")

    # Weekly & Monthly tabs
    tab_weekly, tab_monthly = st.tabs(["Weekly", "Monthly"])
    with tab_weekly:
        if not weekly.empty:
            st.dataframe(weekly, use_container_width=True)
        else:
            st.info("No weekly data available.")
    with tab_monthly:
        if not monthly.empty:
            st.dataframe(monthly, use_container_width=True)
        else:
            st.info("No monthly data available.")
