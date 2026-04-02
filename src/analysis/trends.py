"""Trend analysis for Apple Health time-series data.

Provides daily / weekly / monthly aggregation, rolling averages,
linear-regression trend detection, and period-over-period change %.
"""

from __future__ import annotations

import pandas as pd
import numpy as np
from scipy import stats


def _empty_result() -> dict:
    """Return the canonical empty-result structure."""
    return {
        "daily": pd.DataFrame(),
        "weekly": pd.DataFrame(),
        "monthly": pd.DataFrame(),
        "summary": {
            "current_value": None,
            "trend_direction": None,
            "trend_slope": None,
            "period_change_pct": None,
            "min_value": None,
            "max_value": None,
        },
    }


def analyze_trends(
    df: pd.DataFrame,
    start_date: str | None = None,
    end_date: str | None = None,
) -> dict:
    """Analyse trends in a health-metric DataFrame.

    Parameters
    ----------
    df : pd.DataFrame
        Must contain columns: timestamp, value, unit, source_name,
        device, end_timestamp.
    start_date, end_date : str | None
        Optional date strings in ``YYYY-MM-DD`` format used to filter
        the data before analysis.

    Returns
    -------
    dict
        Keys ``daily``, ``weekly``, ``monthly`` (DataFrames) and
        ``summary`` (dict with scalar statistics).
    """
    if df is None or df.empty:
        return _empty_result()

    # --- copy & coerce types ------------------------------------------------
    df = df.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna(subset=["value"])

    if df.empty:
        return _empty_result()

    # --- optional date-range filter -----------------------------------------
    if start_date is not None:
        start_dt = pd.Timestamp(start_date, tz="UTC")
        df = df[df["timestamp"] >= start_dt]
    if end_date is not None:
        end_dt = pd.Timestamp(end_date, tz="UTC") + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)
        df = df[df["timestamp"] <= end_dt]

    if df.empty:
        return _empty_result()

    # --- set DatetimeIndex for resampling ------------------------------------
    df = df.set_index("timestamp").sort_index()

    # --- resample helpers ----------------------------------------------------
    def _resample(rule: str) -> pd.DataFrame:
        resampled = df["value"].resample(rule).agg(["mean", "min", "max", "count"])
        resampled = resampled.dropna(subset=["mean"])
        return resampled.reset_index()

    daily = _resample("D")
    weekly = _resample("W")
    monthly = _resample("MS")

    if daily.empty:
        return _empty_result()

    # --- rolling averages on daily data --------------------------------------
    daily["rolling_7d"] = daily["mean"].rolling(window=7).mean()
    daily["rolling_30d"] = daily["mean"].rolling(window=30).mean()

    # --- linear regression (slope) on daily means ----------------------------
    y = daily["mean"].values.astype(float)
    x = np.arange(len(y), dtype=float)
    slope, _intercept, _r, _p, _se = stats.linregress(x, y)

    # Classify direction using a relative threshold
    mean_val = np.mean(y)
    threshold = 0.0  # any non-zero slope counts
    if slope > threshold:
        trend_direction = "increasing"
    elif slope < -threshold:
        trend_direction = "decreasing"
    else:
        trend_direction = "stable"

    # --- period-over-period change % (first half vs second half) -------------
    mid = len(y) // 2
    first_half_mean = np.mean(y[:mid]) if mid > 0 else np.nan
    second_half_mean = np.mean(y[mid:]) if mid > 0 else np.nan
    if first_half_mean and not np.isnan(first_half_mean) and first_half_mean != 0:
        period_change_pct = ((second_half_mean - first_half_mean) / first_half_mean) * 100.0
    else:
        period_change_pct = None

    # --- summary dict --------------------------------------------------------
    summary = {
        "current_value": float(y[-1]),
        "trend_direction": trend_direction,
        "trend_slope": float(slope),
        "period_change_pct": float(period_change_pct) if period_change_pct is not None else None,
        "min_value": float(np.min(y)),
        "max_value": float(np.max(y)),
    }

    return {
        "daily": daily,
        "weekly": weekly,
        "monthly": monthly,
        "summary": summary,
    }
