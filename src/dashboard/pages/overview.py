"""Overview page for the Apple Health dashboard."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.analysis.trends import analyze_trends

DATA_DIR = Path("data")

SKIP_FILES = {"workouts", "activity_summary"}

PRIORITY_METRICS = [
    "resting_heart_rate",
    "heart_rate_variability_sdnn",
    "vo2_max",
    "respiratory_rate",
    "oxygen_saturation",
    "step_count",
    "active_energy_burned",
    "sleep_analysis",
]


def _display_name(name: str) -> str:
    """Convert snake_case metric name to Title Case."""
    return name.replace("_", " ").title()


def _sparkline(series: pd.Series) -> go.Figure:
    """Return a tiny Plotly sparkline figure (60 px high)."""
    fig = go.Figure(
        go.Scatter(
            x=series.index,
            y=series.values,
            mode="lines",
            line=dict(width=1.5, color="#1f77b4"),
        )
    )
    fig.update_layout(
        height=60,
        margin=dict(l=0, r=0, t=0, b=0),
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
        showlegend=False,
    )
    return fig


def _load_metric_files() -> dict[str, pd.DataFrame]:
    """Load all metric parquet files, skipping workouts/activity_summary."""
    metrics: dict[str, pd.DataFrame] = {}
    if not DATA_DIR.exists():
        return metrics
    for f in sorted(DATA_DIR.glob("*.parquet")):
        name = f.stem
        if name in SKIP_FILES:
            continue
        try:
            df = pd.read_parquet(f)
            if not df.empty:
                metrics[name] = df
        except Exception:
            continue
    return metrics


def _render_metric_card(name: str, df: pd.DataFrame) -> None:
    """Render a single metric stat card."""
    result = analyze_trends(df)
    summary = result["summary"]
    daily = result["daily"]

    current = summary.get("current_value")
    change = summary.get("period_change_pct")

    st.subheader(_display_name(name))

    delta_str = f"{change:+.1f}%" if change is not None else None
    st.metric(
        label="Current Avg",
        value=f"{current:.1f}" if current is not None else "N/A",
        delta=delta_str,
    )

    # Sparkline: last 30 days of daily mean
    if not daily.empty and "mean" in daily.columns and "timestamp" in daily.columns:
        spark_df = daily.set_index("timestamp")["mean"].tail(30)
        if len(spark_df) > 1:
            st.plotly_chart(_sparkline(spark_df), use_container_width=True)


def render() -> None:
    """Render the Overview page."""
    st.header("Overview")

    metrics = _load_metric_files()

    if not metrics:
        st.warning("No health data found in the data directory.")
        return

    # Order metrics: priority first, then remaining alphabetically
    ordered_names: list[str] = []
    for name in PRIORITY_METRICS:
        if name in metrics:
            ordered_names.append(name)
    for name in sorted(metrics.keys()):
        if name not in ordered_names:
            ordered_names.append(name)

    # Stat cards in a 4-column grid
    cols = st.columns(4)
    for idx, name in enumerate(ordered_names):
        with cols[idx % 4]:
            _render_metric_card(name, metrics[name])

    # --- Activity Summary section ---
    activity_path = DATA_DIR / "activity_summary.parquet"
    if activity_path.exists():
        st.subheader("Activity Summary")
        try:
            activity_df = pd.read_parquet(activity_path)
            if not activity_df.empty:
                st.dataframe(activity_df, use_container_width=True)
        except Exception:
            pass

    # --- Recent Workouts section ---
    workouts_path = DATA_DIR / "workouts.parquet"
    if workouts_path.exists():
        st.subheader("Recent Workouts")
        try:
            workouts_df = pd.read_parquet(workouts_path)
            if not workouts_df.empty:
                st.dataframe(workouts_df, use_container_width=True)
        except Exception:
            pass
