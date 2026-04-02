"""Anomalies page for the Apple Health dashboard."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.analysis.anomalies import detect_anomalies

DATA_DIR = Path("data")

SKIP_FILES = {"workouts", "activity_summary"}


def _display_name(name: str) -> str:
    """Convert snake_case metric name to Title Case."""
    return name.replace("_", " ").title()


def render() -> None:
    """Render the Anomalies page."""
    st.header("Anomalies")

    if not DATA_DIR.exists():
        st.warning("No data directory found.")
        return

    # Detect anomalies across all metric files
    all_anomalies: list[pd.DataFrame] = []
    for f in sorted(DATA_DIR.glob("*.parquet")):
        name = f.stem
        if name in SKIP_FILES:
            continue
        try:
            df = pd.read_parquet(f)
            result = detect_anomalies(df)
            anom_df = result["anomalies"]
            if not anom_df.empty:
                anom_df = anom_df.copy()
                anom_df["metric"] = _display_name(name)
                all_anomalies.append(anom_df)
        except Exception:
            continue

    if not all_anomalies:
        st.info("No anomalies detected across any metrics.")
        return

    combined = pd.concat(all_anomalies, ignore_index=True)

    # Filters
    col_sev, col_met = st.columns(2)
    with col_sev:
        severities = sorted(combined["severity"].unique().tolist())
        selected_severities = st.multiselect(
            "Filter by Severity",
            severities,
            default=severities,
        )
    with col_met:
        metric_names = sorted(combined["metric"].unique().tolist())
        selected_metrics = st.multiselect(
            "Filter by Metric",
            metric_names,
            default=metric_names,
        )

    # Apply filters
    filtered = combined[
        combined["severity"].isin(selected_severities)
        & combined["metric"].isin(selected_metrics)
    ]

    # Summary metrics
    total = len(filtered)
    alerts = int((filtered["severity"] == "alert").sum()) if not filtered.empty else 0
    warnings = int((filtered["severity"] == "warning").sum()) if not filtered.empty else 0

    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Total Anomalies", total)
    with c2:
        st.metric("Alerts", alerts)
    with c3:
        st.metric("Warnings", warnings)

    if filtered.empty:
        st.info("No anomalies match the selected filters.")
        return

    # Scatter timeline
    st.subheader("Anomaly Timeline")
    filtered = filtered.copy()
    filtered["abs_z_score"] = filtered["z_score"].abs()

    color_map = {"alert": "#d62728", "warning": "#ff7f0e", "info": "#1f77b4"}
    fig = px.scatter(
        filtered,
        x="timestamp",
        y="abs_z_score",
        color="severity",
        color_discrete_map=color_map,
        hover_data=["metric", "value", "expected_mean", "z_score"],
        title="Anomalies by Z-Score Over Time",
    )
    fig.update_layout(
        height=450,
        xaxis_title="Date",
        yaxis_title="|Z-Score|",
    )
    st.plotly_chart(fig, use_container_width=True)

    # Detailed table
    st.subheader("Anomaly Details")
    st.dataframe(
        filtered.drop(columns=["abs_z_score"], errors="ignore"),
        use_container_width=True,
    )
