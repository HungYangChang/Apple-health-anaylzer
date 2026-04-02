"""HTML report generator for Apple Health data.

Loads parsed Parquet files, runs trend / correlation / anomaly analyses,
and produces a self-contained HTML report with interactive Plotly charts.
"""

from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

import pandas as pd
import plotly.graph_objects as go

from src.analysis.anomalies import detect_anomalies
from src.analysis.correlations import analyze_correlations
from src.analysis.trends import analyze_trends

# Files that are not per-metric time-series data.
_SKIP_FILES = {"workouts", "activity_summary"}


# ---------------------------------------------------------------------------
# Helper: load Parquet files
# ---------------------------------------------------------------------------

def _load_metrics(
    data_dir: str,
    metrics: Optional[List[str]] = None,
) -> Dict[str, pd.DataFrame]:
    """Load Parquet files from *data_dir*, optionally filtering to *metrics*.

    Returns a mapping of metric name -> DataFrame.  Skips non-metric files
    such as ``workouts.parquet`` and ``activity_summary.parquet``.
    """
    result: Dict[str, pd.DataFrame] = {}
    data_path = Path(data_dir)

    if not data_path.exists():
        return result

    for fpath in sorted(data_path.glob("*.parquet")):
        name = fpath.stem
        if name in _SKIP_FILES:
            continue
        if metrics is not None and name not in metrics:
            continue
        try:
            df = pd.read_parquet(fpath)
            # Only keep DataFrames that have the expected columns
            if "timestamp" in df.columns and "value" in df.columns:
                result[name] = df
        except Exception:
            continue

    return result


# ---------------------------------------------------------------------------
# Helper: display name
# ---------------------------------------------------------------------------

def _metric_display_name(name: str) -> str:
    """Convert a ``snake_case`` metric name to ``Title Case``."""
    return name.replace("_", " ").title()


# ---------------------------------------------------------------------------
# Helper: Plotly trend chart
# ---------------------------------------------------------------------------

def _build_trend_chart(name: str, trend_result: dict) -> str:
    """Return an HTML ``<div>`` with a Plotly time-series chart.

    Shows daily average, 7-day rolling mean, and 30-day rolling mean.
    Uses ``full_html=False`` and ``include_plotlyjs=False`` so the caller
    can inject a single CDN script tag at the top of the page.
    """
    daily = trend_result.get("daily")
    if daily is None or daily.empty:
        return f"<p>No trend data available for {_metric_display_name(name)}.</p>"

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=daily["timestamp"],
        y=daily["mean"],
        mode="lines",
        name="Daily Avg",
        line=dict(width=1, color="#636EFA"),
    ))

    if "rolling_7d" in daily.columns:
        fig.add_trace(go.Scatter(
            x=daily["timestamp"],
            y=daily["rolling_7d"],
            mode="lines",
            name="7-day Rolling",
            line=dict(width=2, color="#EF553B"),
        ))

    if "rolling_30d" in daily.columns:
        fig.add_trace(go.Scatter(
            x=daily["timestamp"],
            y=daily["rolling_30d"],
            mode="lines",
            name="30-day Rolling",
            line=dict(width=2, color="#00CC96"),
        ))

    fig.update_layout(
        title=_metric_display_name(name),
        xaxis_title="Date",
        yaxis_title="Value",
        template="plotly_white",
        height=350,
        margin=dict(l=50, r=30, t=50, b=40),
    )

    return fig.to_html(full_html=False, include_plotlyjs=False)


# ---------------------------------------------------------------------------
# Helper: correlation heatmap
# ---------------------------------------------------------------------------

def _build_correlation_heatmap(corr_result: dict) -> str:
    """Return an HTML ``<div>`` with a Plotly heatmap of the correlation matrix."""
    matrix = corr_result.get("matrix")
    if matrix is None or matrix.empty:
        return "<p>Not enough metrics to compute correlations.</p>"

    labels = [_metric_display_name(c) for c in matrix.columns]

    fig = go.Figure(data=go.Heatmap(
        z=matrix.values,
        x=labels,
        y=labels,
        colorscale="RdBu_r",
        zmin=-1,
        zmax=1,
        text=matrix.values.round(2),
        texttemplate="%{text}",
        hovertemplate="(%{x}, %{y}): %{z:.2f}<extra></extra>",
    ))

    fig.update_layout(
        title="Metric Correlation Matrix",
        template="plotly_white",
        height=max(350, 60 * len(labels)),
        margin=dict(l=120, r=30, t=50, b=120),
    )

    return fig.to_html(full_html=False, include_plotlyjs=False)


# ---------------------------------------------------------------------------
# Helper: anomaly table
# ---------------------------------------------------------------------------

_SEVERITY_COLORS = {
    "alert": "#dc3545",
    "warning": "#ffc107",
    "info": "#17a2b8",
}


def _build_anomaly_section(all_anomalies: pd.DataFrame) -> str:
    """Return an HTML table string summarising detected anomalies."""
    if all_anomalies is None or all_anomalies.empty:
        return "<p>No anomalies detected.</p>"

    rows: List[str] = []
    for _, row in all_anomalies.iterrows():
        severity = row.get("severity", "info")
        color = _SEVERITY_COLORS.get(severity, "#6c757d")
        ts = row.get("timestamp", "")
        if hasattr(ts, "strftime"):
            ts = ts.strftime("%Y-%m-%d")
        metric = _metric_display_name(str(row.get("metric", "")))
        value = f"{row.get('value', 0):.2f}"
        exp_mean = row.get("expected_mean", 0)
        exp_std = row.get("expected_std", 0)
        if pd.notna(exp_mean) and pd.notna(exp_std):
            expected_range = f"{exp_mean:.2f} +/- {exp_std:.2f}"
        else:
            expected_range = "N/A"
        rows.append(
            f"<tr>"
            f"<td>{ts}</td>"
            f"<td>{metric}</td>"
            f"<td>{value}</td>"
            f"<td>{expected_range}</td>"
            f'<td style="color:{color};font-weight:bold;">{severity}</td>'
            f"</tr>"
        )

    table = (
        '<table class="anomaly-table">'
        "<thead><tr>"
        "<th>Date</th><th>Metric</th><th>Value</th>"
        "<th>Expected Range</th><th>Severity</th>"
        "</tr></thead>"
        "<tbody>" + "\n".join(rows) + "</tbody>"
        "</table>"
    )
    return table


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

def generate_report(
    data_dir: str,
    output_path: str,
    metrics: Optional[List[str]] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> str:
    """Generate an HTML health report and write it to *output_path*.

    Parameters
    ----------
    data_dir : str
        Directory containing Parquet files produced by the parser.
    output_path : str
        Destination HTML file path.  Parent directories are created as
        needed.
    metrics : list[str] | None
        Optional list of metric names to include.  ``None`` means all.
    start_date, end_date : str | None
        Optional ``YYYY-MM-DD`` date bounds forwarded to trend analysis.

    Returns
    -------
    str
        The absolute path of the written report file.
    """
    # -- 1. Load data --------------------------------------------------------
    loaded = _load_metrics(data_dir, metrics)

    # -- 2. Run analyses -----------------------------------------------------
    trend_results: Dict[str, dict] = {}
    anomaly_frames: List[pd.DataFrame] = []
    total_anomaly_count = 0

    for name, df in loaded.items():
        trend_results[name] = analyze_trends(df, start_date, end_date)

        anom = detect_anomalies(df)
        anom_df = anom["anomalies"]
        if not anom_df.empty:
            anom_df = anom_df.copy()
            anom_df["metric"] = name
            anomaly_frames.append(anom_df)
        total_anomaly_count += anom["summary"]["total_anomalies"]

    all_anomalies = (
        pd.concat(anomaly_frames, ignore_index=True)
        if anomaly_frames
        else pd.DataFrame()
    )

    # Correlations (need >= 2 metrics with numeric data)
    corr_metrics = {
        name: df for name, df in loaded.items()
        if pd.to_numeric(df["value"], errors="coerce").notna().any()
    }
    corr_result: dict = {"matrix": pd.DataFrame(), "top_correlations": [], "lagged": []}
    if len(corr_metrics) >= 2:
        # Ensure value column is numeric for correlation
        numeric_metrics = {}
        for name, df in corr_metrics.items():
            df_copy = df.copy()
            df_copy["value"] = pd.to_numeric(df_copy["value"], errors="coerce")
            df_copy = df_copy.dropna(subset=["value"])
            if not df_copy.empty:
                numeric_metrics[name] = df_copy
        if len(numeric_metrics) >= 2:
            corr_result = analyze_correlations(numeric_metrics)

    # -- 3. Build HTML -------------------------------------------------------
    report_date = datetime.now().strftime("%Y-%m-%d %H:%M")

    # Executive summary rows
    exec_rows: List[str] = []
    for name, tr in trend_results.items():
        summary = tr.get("summary", {})
        current = summary.get("current_value")
        direction = summary.get("trend_direction", "N/A")
        current_str = f"{current:.2f}" if current is not None else "N/A"
        arrow = {"increasing": "&#x2191;", "decreasing": "&#x2193;", "stable": "&#x2194;"}.get(direction, "")
        exec_rows.append(
            f"<tr><td>{_metric_display_name(name)}</td>"
            f"<td>{current_str}</td>"
            f"<td>{arrow} {direction}</td></tr>"
        )

    exec_table = (
        '<table class="summary-table"><thead><tr>'
        "<th>Metric</th><th>Current Avg</th><th>Trend</th>"
        "</tr></thead><tbody>"
        + "\n".join(exec_rows)
        + "</tbody></table>"
    )

    # Trend charts
    trend_charts = "\n".join(
        _build_trend_chart(name, tr)
        for name, tr in trend_results.items()
    )

    # Correlation heatmap + top-10 list
    heatmap_html = _build_correlation_heatmap(corr_result)
    top_corrs = corr_result.get("top_correlations", [])[:10]
    if top_corrs:
        corr_list_items = "\n".join(
            f"<li>{_metric_display_name(c['metric_1'])} &harr; "
            f"{_metric_display_name(c['metric_2'])}: "
            f"r = {c['pearson']:.3f}</li>"
            for c in top_corrs
        )
        corr_list_html = f"<h3>Top Correlations</h3><ol>{corr_list_items}</ol>"
    else:
        corr_list_html = "<p>Not enough data for correlation ranking.</p>"

    # Anomaly section
    anomaly_html = _build_anomaly_section(all_anomalies)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Apple Health Report - {report_date}</title>
<script src="https://cdn.plot.ly/plotly-2.27.0.min.js"></script>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
         max-width: 1100px; margin: 0 auto; padding: 20px; color: #333; }}
  h1 {{ color: #1a1a2e; border-bottom: 2px solid #e94560; padding-bottom: 10px; }}
  h2 {{ color: #1a1a2e; margin-top: 40px; border-bottom: 1px solid #ddd; padding-bottom: 6px; }}
  table {{ border-collapse: collapse; width: 100%; margin: 16px 0; }}
  th, td {{ border: 1px solid #ddd; padding: 8px 12px; text-align: left; }}
  th {{ background: #f8f9fa; }}
  tr:nth-child(even) {{ background: #f8f9fa; }}
  .summary-table {{ max-width: 600px; }}
  .anomaly-table {{ font-size: 0.9em; }}
  .meta {{ color: #666; font-size: 0.9em; }}
</style>
</head>
<body>
<h1>Apple Health Report</h1>
<p class="meta">Generated on {report_date} | Metrics analysed: {len(loaded)}</p>

<h2>Executive Summary</h2>
{exec_table}
<p>Total anomalies detected: <strong>{total_anomaly_count}</strong></p>

<h2>Trends</h2>
{trend_charts}

<h2>Correlations</h2>
{heatmap_html}
{corr_list_html}

<h2>Anomalies</h2>
{anomaly_html}

</body>
</html>"""

    # -- 4. Write file -------------------------------------------------------
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")

    return str(out.resolve())
