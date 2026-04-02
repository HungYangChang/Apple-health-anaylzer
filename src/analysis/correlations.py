"""Correlation analysis for Apple Health metrics.

Computes Pearson and Spearman correlations (with p-values) across all
metric pairs, plus lagged Pearson correlations for temporal analysis.
"""

from __future__ import annotations

from itertools import combinations
from typing import Any, Dict, List

import numpy as np
import pandas as pd
from scipy import stats


def _align_daily(metrics: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Align all metrics to a common daily index using mean aggregation.

    Each input DataFrame must have 'timestamp' and 'value' columns.
    Returns a DataFrame with one column per metric, indexed by date.
    """
    daily_series: Dict[str, pd.Series] = {}
    for name, df in metrics.items():
        s = df.set_index("timestamp")["value"]
        # Ensure the index is a DatetimeIndex for resampling
        s.index = pd.to_datetime(s.index)
        daily = s.resample("D").mean()
        daily_series[name] = daily
    aligned = pd.DataFrame(daily_series)
    return aligned


def analyze_correlations(
    metrics: Dict[str, pd.DataFrame],
    max_lag: int = 3,
) -> Dict[str, Any]:
    """Analyse pairwise correlations between health metrics.

    Parameters
    ----------
    metrics : dict
        Mapping of metric name to DataFrame with 'timestamp' and 'value'
        columns.
    max_lag : int, optional
        Maximum number of lag days for lagged correlation analysis
        (default 3).

    Returns
    -------
    dict with keys
        matrix : pd.DataFrame
            Pearson correlation matrix (metrics x metrics).
        top_correlations : list[dict]
            Unique metric pairs ranked by |Pearson r|, each dict containing
            metric_1, metric_2, pearson, pearson_p, spearman, spearman_p,
            n_samples.
        lagged : list[dict]
            Lagged Pearson correlations for lags 1..max_lag, each dict
            containing metric_1, metric_2, lag_days, pearson, pearson_p,
            n_samples.
    """
    aligned = _align_daily(metrics)

    # ── Pearson correlation matrix ────────────────────────────────────
    matrix = aligned.corr(method="pearson")

    # ── Pairwise statistics ───────────────────────────────────────────
    names = list(aligned.columns)
    top_correlations: List[Dict[str, Any]] = []

    for name_a, name_b in combinations(names, 2):
        pair = aligned[[name_a, name_b]].dropna()
        n = len(pair)
        if n < 3:
            continue
        a_vals = pair[name_a].values
        b_vals = pair[name_b].values

        pearson_r, pearson_p = stats.pearsonr(a_vals, b_vals)
        spearman_r, spearman_p = stats.spearmanr(a_vals, b_vals)

        top_correlations.append(
            {
                "metric_1": name_a,
                "metric_2": name_b,
                "pearson": float(pearson_r),
                "pearson_p": float(pearson_p),
                "spearman": float(spearman_r),
                "spearman_p": float(spearman_p),
                "n_samples": n,
            }
        )

    # Rank by absolute Pearson strength (strongest first)
    top_correlations.sort(key=lambda d: abs(d["pearson"]), reverse=True)

    # ── Lagged correlations ───────────────────────────────────────────
    lagged: List[Dict[str, Any]] = []

    for name_a, name_b in combinations(names, 2):
        for lag in range(1, max_lag + 1):
            shifted_b = aligned[name_b].shift(lag)
            pair = pd.DataFrame(
                {"a": aligned[name_a], "b": shifted_b}
            ).dropna()
            n = len(pair)
            if n < 3:
                continue
            r, p = stats.pearsonr(pair["a"].values, pair["b"].values)
            lagged.append(
                {
                    "metric_1": name_a,
                    "metric_2": name_b,
                    "lag_days": lag,
                    "pearson": float(r),
                    "pearson_p": float(p),
                    "n_samples": n,
                }
            )

    return {
        "matrix": matrix,
        "top_correlations": top_correlations,
        "lagged": lagged,
    }
