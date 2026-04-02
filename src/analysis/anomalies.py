"""Anomaly detection for Apple Health metrics using z-score analysis."""

from __future__ import annotations

import pandas as pd
import numpy as np


def _assign_severity(z_score: float) -> str:
    """Return severity label based on the absolute z-score.

    - "alert"   for |z| >= 3.0
    - "warning" for |z| >= 2.5
    - "info"    otherwise
    """
    abs_z = abs(z_score)
    if abs_z >= 3.0:
        return "alert"
    if abs_z >= 2.5:
        return "warning"
    return "info"


def detect_anomalies(
    df: pd.DataFrame,
    window: int = 30,
    threshold: float = 2.0,
) -> dict:
    """Detect anomalies in a health-metric time series.

    Parameters
    ----------
    df : DataFrame
        Must contain columns: timestamp, value, unit, source_name, device,
        end_timestamp.
    window : int
        Rolling window size in days (default 30).
    threshold : float
        Z-score threshold for flagging anomalies (default 2.0).

    Returns
    -------
    dict with keys:
        anomalies : DataFrame
            Columns: timestamp, value, expected_mean, expected_std, z_score,
            severity.
        summary : dict
            Keys: total_anomalies (int), by_severity (dict of severity -> count).
    """
    empty_result = {
        "anomalies": pd.DataFrame(
            columns=[
                "timestamp",
                "value",
                "expected_mean",
                "expected_std",
                "z_score",
                "severity",
            ]
        ),
        "summary": {"total_anomalies": 0, "by_severity": {}},
    }

    if df is None or df.empty:
        return empty_result

    # --- Prepare data --------------------------------------------------------
    work = df.copy()
    work["timestamp"] = pd.to_datetime(work["timestamp"], utc=True)
    work["value"] = pd.to_numeric(work["value"], errors="coerce")
    work = work.dropna(subset=["value"])

    if len(work) < window:
        return empty_result

    # --- Daily averages ------------------------------------------------------
    work = work.set_index("timestamp")
    daily = work["value"].resample("D").mean().dropna()

    if len(daily) < window:
        return empty_result

    # --- Rolling statistics --------------------------------------------------
    min_periods = window // 2
    rolling_mean = daily.rolling(window=window, center=True, min_periods=min_periods).mean()
    rolling_std = daily.rolling(window=window, center=True, min_periods=min_periods).std()

    # Replace 0 std with NaN to avoid division by zero
    rolling_std = rolling_std.replace(0, np.nan)

    # --- Z-scores ------------------------------------------------------------
    z_scores = (daily - rolling_mean) / rolling_std

    # --- Flag anomalies ------------------------------------------------------
    anomaly_mask = z_scores.abs() >= threshold
    anomaly_dates = z_scores[anomaly_mask]

    if anomaly_dates.empty:
        return empty_result

    anomalies = pd.DataFrame(
        {
            "timestamp": anomaly_dates.index,
            "value": daily.loc[anomaly_dates.index].values,
            "expected_mean": rolling_mean.loc[anomaly_dates.index].values,
            "expected_std": rolling_std.loc[anomaly_dates.index].values,
            "z_score": anomaly_dates.values,
            "severity": [_assign_severity(z) for z in anomaly_dates.values],
        }
    )

    # --- Summary -------------------------------------------------------------
    severity_counts = anomalies["severity"].value_counts().to_dict()

    return {
        "anomalies": anomalies,
        "summary": {
            "total_anomalies": int(len(anomalies)),
            "by_severity": severity_counts,
        },
    }
