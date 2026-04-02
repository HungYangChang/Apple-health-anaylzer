"""Tests for anomaly detection (z-score based)."""

from __future__ import annotations

import pandas as pd
import numpy as np
import pytest

from src.analysis.anomalies import detect_anomalies, _assign_severity


# ── Fixtures ──────────────────────────────────────────────────────────────


@pytest.fixture
def metric_with_anomaly() -> pd.DataFrame:
    """60 days of stable heart-rate data with an injected anomaly on day 45."""
    rng = np.random.default_rng(42)
    n_days = 60
    dates = pd.date_range("2025-01-01", periods=n_days, freq="D", tz="UTC")
    values = rng.normal(loc=70, scale=2, size=n_days)

    # Inject anomaly on day 45 (index 44)
    values[44] = 85.0

    return pd.DataFrame(
        {
            "timestamp": dates,
            "value": values,
            "unit": "count/min",
            "source_name": "Apple Watch",
            "device": "Watch7,2",
            "end_timestamp": dates,
        }
    )


@pytest.fixture
def stable_metric() -> pd.DataFrame:
    """60 days of perfectly constant value (no variation)."""
    n_days = 60
    dates = pd.date_range("2025-01-01", periods=n_days, freq="D", tz="UTC")

    return pd.DataFrame(
        {
            "timestamp": dates,
            "value": 70.0,
            "unit": "count/min",
            "source_name": "Apple Watch",
            "device": "Watch7,2",
            "end_timestamp": dates,
        }
    )


# ── Tests ─────────────────────────────────────────────────────────────────


def test_detects_injected_anomaly(metric_with_anomaly):
    """The spike on 2025-02-14 (day 45) should be flagged."""
    result = detect_anomalies(metric_with_anomaly)
    anomalies = result["anomalies"]

    assert not anomalies.empty, "Expected at least one anomaly"

    anomaly_dates = anomalies["timestamp"].dt.date.tolist()
    from datetime import date

    assert date(2025, 2, 14) in anomaly_dates, (
        f"Expected anomaly on 2025-02-14 but got {anomaly_dates}"
    )


def test_anomalies_have_expected_columns(metric_with_anomaly):
    """Returned anomaly DataFrame must have the required columns."""
    result = detect_anomalies(metric_with_anomaly)
    anomalies = result["anomalies"]

    expected_cols = {
        "timestamp",
        "value",
        "expected_mean",
        "expected_std",
        "z_score",
        "severity",
    }
    assert expected_cols.issubset(set(anomalies.columns))


def test_severity_levels_are_valid(metric_with_anomaly):
    """All severity values must be in {info, warning, alert}.
    The big spike (value=85) should be 'alert'."""
    result = detect_anomalies(metric_with_anomaly)
    anomalies = result["anomalies"]

    valid_severities = {"info", "warning", "alert"}
    assert set(anomalies["severity"].unique()).issubset(valid_severities)

    # The 85.0 anomaly should be severe enough for "alert"
    spike_row = anomalies[anomalies["value"] == 85.0]
    assert not spike_row.empty, "Spike row with value=85.0 not found"
    assert spike_row.iloc[0]["severity"] == "alert"


def test_no_anomalies_in_stable_data(stable_metric):
    """Constant data has std=0 -> NaN -> no z-scores -> no detections."""
    result = detect_anomalies(stable_metric)
    assert result["anomalies"].empty
    assert result["summary"]["total_anomalies"] == 0


def test_summary_structure(metric_with_anomaly):
    """Summary must contain total_anomalies and by_severity."""
    result = detect_anomalies(metric_with_anomaly)
    summary = result["summary"]

    assert "total_anomalies" in summary
    assert "by_severity" in summary
    assert isinstance(summary["total_anomalies"], int)
    assert isinstance(summary["by_severity"], dict)
    assert summary["total_anomalies"] == len(result["anomalies"])


def test_empty_dataframe_returns_zero_anomalies():
    """An empty DataFrame should produce 0 anomalies."""
    empty_df = pd.DataFrame(
        columns=["timestamp", "value", "unit", "source_name", "device", "end_timestamp"]
    )
    result = detect_anomalies(empty_df)

    assert result["anomalies"].empty
    assert result["summary"]["total_anomalies"] == 0
    assert result["summary"]["by_severity"] == {}


# ── _assign_severity unit tests ──────────────────────────────────────────


def test_assign_severity_alert():
    assert _assign_severity(3.0) == "alert"
    assert _assign_severity(-3.5) == "alert"


def test_assign_severity_warning():
    assert _assign_severity(2.5) == "warning"
    assert _assign_severity(-2.8) == "warning"


def test_assign_severity_info():
    assert _assign_severity(1.0) == "info"
    assert _assign_severity(-2.4) == "info"
    assert _assign_severity(0.0) == "info"
