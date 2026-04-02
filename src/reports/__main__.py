"""CLI entry point for the HTML report generator.

Usage::

    python -m src.reports --last 90d --output output/my_report.html
    python -m src.reports --start 2025-01-01 --end 2025-03-31
    python -m src.reports --metrics heart_rate,step_count --no-open
"""

from __future__ import annotations

import argparse
import re
import webbrowser
from datetime import date, timedelta

from src.reports.generator import generate_report

_LAST_PATTERN = re.compile(r"^(\d+)([dDwWmMyY])$")


def _parse_last(value: str) -> date:
    """Convert a ``--last`` value like ``90d`` or ``6m`` to a start date."""
    m = _LAST_PATTERN.match(value)
    if not m:
        raise argparse.ArgumentTypeError(
            f"Invalid --last value '{value}'. Use e.g. 90d, 12w, 6m, 1y."
        )
    n = int(m.group(1))
    unit = m.group(2).lower()
    today = date.today()
    if unit == "d":
        return today - timedelta(days=n)
    if unit == "w":
        return today - timedelta(weeks=n)
    if unit == "m":
        return today - timedelta(days=n * 30)
    if unit == "y":
        return today - timedelta(days=n * 365)
    raise argparse.ArgumentTypeError(f"Unknown unit '{unit}'.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate an HTML Apple Health report with Plotly charts.",
    )
    parser.add_argument(
        "--data-dir",
        default="data",
        help="Directory containing parsed Parquet files (default: data).",
    )
    parser.add_argument(
        "--start",
        default=None,
        help="Start date (YYYY-MM-DD) for trend analysis.",
    )
    parser.add_argument(
        "--end",
        default=None,
        help="End date (YYYY-MM-DD) for trend analysis.",
    )
    parser.add_argument(
        "--last",
        default=None,
        help="Relative look-back period, e.g. 90d, 12w, 6m, 1y. "
             "Overrides --start.",
    )
    parser.add_argument(
        "--metrics",
        default=None,
        help="Comma-separated list of metric names to include.",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Output HTML file path (default: output/report_YYYY-MM-DD.html).",
    )
    parser.add_argument(
        "--no-open",
        action="store_true",
        help="Do not open the report in the default browser.",
    )

    args = parser.parse_args()

    # Resolve start date from --last
    start_date = args.start
    if args.last:
        start_date = _parse_last(args.last).isoformat()

    # Metrics list
    metrics = None
    if args.metrics:
        metrics = [m.strip() for m in args.metrics.split(",") if m.strip()]

    # Output path
    output_path = args.output
    if output_path is None:
        today_str = date.today().isoformat()
        output_path = f"output/report_{today_str}.html"

    report_file = generate_report(
        data_dir=args.data_dir,
        output_path=output_path,
        metrics=metrics,
        start_date=start_date,
        end_date=args.end,
    )

    print(f"Report written to {report_file}")

    if not args.no_open:
        webbrowser.open(f"file://{report_file}")


if __name__ == "__main__":
    main()
