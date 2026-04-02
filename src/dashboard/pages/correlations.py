"""Correlations page for the Apple Health dashboard."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.analysis.correlations import analyze_correlations

DATA_DIR = Path("data")

SKIP_FILES = {"workouts", "activity_summary"}


def _display_name(name: str) -> str:
    """Convert snake_case metric name to Title Case."""
    return name.replace("_", " ").title()


def _load_numeric_metrics() -> dict[str, pd.DataFrame]:
    """Load metric parquet files that have a numeric 'value' column."""
    metrics: dict[str, pd.DataFrame] = {}
    if not DATA_DIR.exists():
        return metrics
    for f in sorted(DATA_DIR.glob("*.parquet")):
        name = f.stem
        if name in SKIP_FILES:
            continue
        try:
            df = pd.read_parquet(f)
            if df.empty or "value" not in df.columns:
                continue
            df["value"] = pd.to_numeric(df["value"], errors="coerce")
            df = df.dropna(subset=["value"])
            if not df.empty and "timestamp" in df.columns:
                metrics[name] = df
        except Exception:
            continue
    return metrics


def render() -> None:
    """Render the Correlations page."""
    st.header("Correlations")

    metrics = _load_numeric_metrics()

    if len(metrics) < 2:
        st.warning("At least 2 metrics with numeric values are required for correlation analysis.")
        return

    # Method selection
    method = st.radio("Correlation Method", ["Pearson", "Spearman"], horizontal=True)

    # Run analysis
    result = analyze_correlations(metrics)
    matrix = result["matrix"]
    top_corrs = result["top_correlations"]
    lagged = result["lagged"]

    # If Spearman is selected, recompute the matrix
    if method == "Spearman":
        from src.analysis.correlations import _align_daily

        aligned = _align_daily(metrics)
        matrix = aligned.corr(method="spearman")

    # --- Heatmap ---
    st.subheader("Correlation Matrix")
    display_labels = [_display_name(c) for c in matrix.columns]

    fig_heatmap = go.Figure(
        go.Heatmap(
            z=matrix.values,
            x=display_labels,
            y=display_labels,
            colorscale="RdBu_r",
            zmin=-1,
            zmax=1,
            text=matrix.values.round(2),
            texttemplate="%{text}",
            hovertemplate="<b>%{x}</b> vs <b>%{y}</b><br>r = %{z:.3f}<extra></extra>",
        )
    )
    fig_heatmap.update_layout(height=500, xaxis_tickangle=-45)
    st.plotly_chart(fig_heatmap, use_container_width=True)

    # --- Top 15 correlations table ---
    st.subheader("Top 15 Correlations")
    if top_corrs:
        top_df = pd.DataFrame(top_corrs[:15])
        top_df["metric_1"] = top_df["metric_1"].apply(_display_name)
        top_df["metric_2"] = top_df["metric_2"].apply(_display_name)
        st.dataframe(top_df, use_container_width=True)
    else:
        st.info("No correlation pairs available.")

    # --- Scatter plot section ---
    st.subheader("Scatter Plot")
    metric_names = sorted(metrics.keys())
    col_a, col_b = st.columns(2)
    with col_a:
        metric_a = st.selectbox("X-axis Metric", metric_names, format_func=_display_name, key="scatter_x")
    with col_b:
        default_b = 1 if len(metric_names) > 1 else 0
        metric_b = st.selectbox("Y-axis Metric", metric_names, index=default_b, format_func=_display_name, key="scatter_y")

    if metric_a and metric_b and metric_a != metric_b:
        # Align by day
        df_a = metrics[metric_a].copy()
        df_b = metrics[metric_b].copy()
        df_a["timestamp"] = pd.to_datetime(df_a["timestamp"])
        df_b["timestamp"] = pd.to_datetime(df_b["timestamp"])
        daily_a = df_a.set_index("timestamp")["value"].resample("D").mean().dropna()
        daily_b = df_b.set_index("timestamp")["value"].resample("D").mean().dropna()
        scatter_df = pd.DataFrame({
            _display_name(metric_a): daily_a,
            _display_name(metric_b): daily_b,
        }).dropna()

        if len(scatter_df) >= 3:
            fig_scatter = px.scatter(
                scatter_df,
                x=_display_name(metric_a),
                y=_display_name(metric_b),
                trendline="ols",
                title=f"{_display_name(metric_a)} vs {_display_name(metric_b)}",
            )
            fig_scatter.update_layout(height=450)
            st.plotly_chart(fig_scatter, use_container_width=True)
        else:
            st.info("Not enough overlapping data points for a scatter plot.")
    elif metric_a == metric_b:
        st.info("Select two different metrics for the scatter plot.")

    # --- Lagged correlations table ---
    st.subheader("Lagged Correlations (Top 10)")
    if lagged:
        lagged_sorted = sorted(lagged, key=lambda d: abs(d["pearson"]), reverse=True)
        lagged_df = pd.DataFrame(lagged_sorted[:10])
        lagged_df["metric_1"] = lagged_df["metric_1"].apply(_display_name)
        lagged_df["metric_2"] = lagged_df["metric_2"].apply(_display_name)
        st.dataframe(lagged_df, use_container_width=True)
    else:
        st.info("No lagged correlations available.")
