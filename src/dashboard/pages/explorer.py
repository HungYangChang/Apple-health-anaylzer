"""Data Explorer page for the Apple Health dashboard."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

DATA_DIR = Path("data")


def _display_name(name: str) -> str:
    """Convert snake_case metric name to Title Case."""
    return name.replace("_", " ").title()


def render() -> None:
    """Render the Data Explorer page."""
    st.header("Data Explorer")

    if not DATA_DIR.exists():
        st.warning("No data directory found.")
        return

    # List all datasets (including workouts and activity_summary)
    datasets = sorted(f.stem for f in DATA_DIR.glob("*.parquet"))
    if not datasets:
        st.warning("No datasets found.")
        return

    selected = st.selectbox("Select Dataset", datasets, format_func=_display_name)

    df = pd.read_parquet(DATA_DIR / f"{selected}.parquet")
    if df.empty:
        st.info("Selected dataset is empty.")
        return

    # --- Date filter ---
    date_col = None
    if "timestamp" in df.columns:
        date_col = "timestamp"
    elif "date" in df.columns:
        date_col = "date"

    if date_col is not None:
        dt_series = pd.to_datetime(df[date_col], errors="coerce")
        valid_mask = dt_series.notna()
        if valid_mask.any():
            min_date = dt_series[valid_mask].min().date()
            max_date = dt_series[valid_mask].max().date()
            col_s, col_e = st.columns(2)
            with col_s:
                filter_start = st.date_input("Start Date", value=min_date, min_value=min_date, max_value=max_date, key="explorer_start")
            with col_e:
                filter_end = st.date_input("End Date", value=max_date, min_value=min_date, max_value=max_date, key="explorer_end")

            mask = (dt_series >= pd.Timestamp(filter_start)) & (dt_series <= pd.Timestamp(filter_end) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1))
            df = df[mask]

    # --- Source filter ---
    if "source_name" in df.columns:
        sources = df["source_name"].dropna().unique().tolist()
        if len(sources) > 1:
            selected_sources = st.multiselect(
                "Filter by Source",
                sorted(sources),
                default=sorted(sources),
            )
            df = df[df["source_name"].isin(selected_sources)]

    if df.empty:
        st.info("No data matches the selected filters.")
        return

    # --- Stats row for numeric value columns ---
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    if numeric_cols:
        st.subheader("Statistics")
        stats_cols = st.columns(4)
        # Pick the primary value column if it exists, otherwise use all numeric
        value_cols = ["value"] if "value" in numeric_cols else numeric_cols
        for col_name in value_cols:
            series = df[col_name].dropna()
            if series.empty:
                continue
            with stats_cols[0]:
                st.metric(f"Mean ({_display_name(col_name)})", f"{series.mean():.2f}")
            with stats_cols[1]:
                st.metric(f"Median ({_display_name(col_name)})", f"{series.median():.2f}")
            with stats_cols[2]:
                st.metric(f"Min ({_display_name(col_name)})", f"{series.min():.2f}")
            with stats_cols[3]:
                st.metric(f"Max ({_display_name(col_name)})", f"{series.max():.2f}")

    # --- Full dataframe ---
    st.subheader("Data")
    st.dataframe(df, use_container_width=True)

    # --- Download CSV ---
    csv = df.to_csv(index=False)
    st.download_button(
        label="Download as CSV",
        data=csv,
        file_name=f"{selected}.csv",
        mime="text/csv",
    )
