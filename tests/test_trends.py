"""Tests for src.analysis.trends – trend analyser."""

from datetime import datetime, timezone, timedelta

import numpy as np
import pandas as pd
import pytest

from src.analysis.trends import analyze_trends


# ── fixture: 30 days of synthetic heart-rate data with upward trend ──────

@pytest.fixture
def heart_rate_df():
    """Generate 30 days of heart-rate samples with a known upward trend.

    Base 65 bpm, +0.2 bpm per day, Gaussian noise std=2, seed 42.
    One sample per day at midnight UTC.
    """
    rng = np.random.default_rng(42)
    n_days = 30
    timestamps = [
        datetime(2025, 1, 1, tzinfo=timezone.utc) + timedelta(days=i)
        for i in range(n_days)
    ]
    values = [65 + 0.2 * i + rng.normal(0, 2) for i in range(n_days)]

    return pd.DataFrame(
        {
            "timestamp": timestamps,
            "value": values,
            "unit": "count/min",
            "source_name": "Apple Watch",
            "device": "<<HKDevice ...>>",
            "end_timestamp": timestamps,
        }
    )


# ── daily aggregates ─────────────────────────────────────────────────────

def test_daily_aggregates_row_count(heart_rate_df):
    result = analyze_trends(heart_rate_df)
    assert len(result["daily"]) == 30


# ── weekly aggregates ────────────────────────────────────────────────────

def test_weekly_aggregates_row_count(heart_rate_df):
    result = analyze_trends(heart_rate_df)
    assert len(result["weekly"]) >= 4


# ── monthly aggregates ───────────────────────────────────────────────────

def test_monthly_aggregates_row_count(heart_rate_df):
    result = analyze_trends(heart_rate_df)
    assert len(result["monthly"]) >= 1


# ── rolling averages ────────────────────────────────────────────────────

def test_rolling_averages_present(heart_rate_df):
    daily = analyze_trends(heart_rate_df)["daily"]
    assert "rolling_7d" in daily.columns
    assert "rolling_30d" in daily.columns


def test_rolling_7d_first_six_nan(heart_rate_df):
    daily = analyze_trends(heart_rate_df)["daily"]
    assert daily["rolling_7d"].iloc[:6].isna().all()


# ── summary keys ─────────────────────────────────────────────────────────

def test_summary_has_expected_keys(heart_rate_df):
    summary = analyze_trends(heart_rate_df)["summary"]
    expected_keys = {
        "current_value",
        "trend_direction",
        "trend_slope",
        "period_change_pct",
        "min_value",
        "max_value",
    }
    assert set(summary.keys()) == expected_keys


# ── trend detection ──────────────────────────────────────────────────────

def test_detects_upward_trend(heart_rate_df):
    summary = analyze_trends(heart_rate_df)["summary"]
    assert summary["trend_direction"] == "increasing"
    assert summary["trend_slope"] > 0


# ── date range filter ───────────────────────────────────────────────────

def test_date_range_filter(heart_rate_df):
    result = analyze_trends(
        heart_rate_df,
        start_date="2025-01-05",
        end_date="2025-01-15",
    )
    # 11 days inclusive: Jan 5 through Jan 15
    assert len(result["daily"]) == 11


# ── empty DataFrame ─────────────────────────────────────────────────────

def test_empty_dataframe_returns_empty_results():
    empty_df = pd.DataFrame(
        columns=["timestamp", "value", "unit", "source_name", "device", "end_timestamp"]
    )
    result = analyze_trends(empty_df)

    assert result["daily"].empty
    assert result["weekly"].empty
    assert result["monthly"].empty

    summary = result["summary"]
    assert summary["current_value"] is None
    assert summary["trend_direction"] is None
    assert summary["trend_slope"] is None
    assert summary["period_change_pct"] is None
    assert summary["min_value"] is None
    assert summary["max_value"] is None
