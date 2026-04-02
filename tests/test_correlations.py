"""Tests for the correlation analyzer."""

import numpy as np
import pandas as pd
import pytest

from src.analysis.correlations import analyze_correlations


# ── Fixtures ──────────────────────────────────────────────────────────


@pytest.fixture()
def three_metrics():
    """Create 3 metrics over 30 days with rng seed 42.

    metric_a and metric_b are linearly derived from the same base
    signal, so they should be strongly positively correlated.
    metric_c is pure noise and should be uncorrelated with the others.
    """
    rng = np.random.default_rng(42)
    base = rng.normal(0, 1, 30)
    dates = pd.date_range("2025-01-01", periods=30, freq="D")

    metric_a = pd.DataFrame(
        {"timestamp": dates, "value": base * 10 + 50}
    )
    metric_b = pd.DataFrame(
        {"timestamp": dates, "value": base * 5 + 100}
    )
    metric_c = pd.DataFrame(
        {"timestamp": dates, "value": rng.normal(70, 5, 30)}
    )

    return {"metric_a": metric_a, "metric_b": metric_b, "metric_c": metric_c}


# ── Matrix shape ──────────────────────────────────────────────────────


def test_matrix_shape(three_metrics):
    result = analyze_correlations(three_metrics)
    matrix = result["matrix"]
    assert matrix.shape == (3, 3)
    assert list(matrix.columns) == ["metric_a", "metric_b", "metric_c"]
    assert list(matrix.index) == ["metric_a", "metric_b", "metric_c"]


# ── Strong positive correlation between a and b ───────────────────────


def test_strong_positive_correlation_ab(three_metrics):
    result = analyze_correlations(three_metrics)
    matrix = result["matrix"]
    assert matrix.loc["metric_a", "metric_b"] > 0.9


# ── Top correlations ranking ─────────────────────────────────────────


def test_top_correlations_ranked(three_metrics):
    result = analyze_correlations(three_metrics)
    top = result["top_correlations"]
    # Should have 3 unique pairs: (a,b), (a,c), (b,c)
    assert len(top) == 3
    # The strongest pair should be a/b
    first = top[0]
    pair_names = {first["metric_1"], first["metric_2"]}
    assert pair_names == {"metric_a", "metric_b"}
    assert abs(first["pearson"]) > 0.9
    # Verify ranking: each |pearson| >= next
    for i in range(len(top) - 1):
        assert abs(top[i]["pearson"]) >= abs(top[i + 1]["pearson"])


# ── Spearman values present ──────────────────────────────────────────


def test_spearman_values_present(three_metrics):
    result = analyze_correlations(three_metrics)
    for entry in result["top_correlations"]:
        assert "spearman" in entry
        assert "spearman_p" in entry
        assert isinstance(entry["spearman"], float)
        assert isinstance(entry["spearman_p"], float)


# ── Lagged correlations ──────────────────────────────────────────────


def test_lagged_correlations_nonempty(three_metrics):
    result = analyze_correlations(three_metrics)
    lagged = result["lagged"]
    assert len(lagged) > 0
    for entry in lagged:
        assert "metric_1" in entry
        assert "metric_2" in entry
        assert "lag_days" in entry
        assert "pearson" in entry
        assert "pearson_p" in entry
        assert "n_samples" in entry
        assert 1 <= entry["lag_days"] <= 3


# ── Single metric edge case ──────────────────────────────────────────


def test_single_metric():
    dates = pd.date_range("2025-01-01", periods=10, freq="D")
    single = {
        "only_metric": pd.DataFrame(
            {"timestamp": dates, "value": range(10)}
        )
    }
    result = analyze_correlations(single)
    assert result["matrix"].shape == (1, 1)
    assert result["top_correlations"] == []
    assert result["lagged"] == []
