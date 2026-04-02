# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Setup
python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt

# Parse Apple Health export XML into Parquet files in data/
python -m src.parser exports/apple_health_export/export.xml

# Generate HTML report (opens in browser by default)
python -m src.reports
python -m src.reports --last 90d --metrics heart_rate,step_count --no-open

# Launch Streamlit dashboard
streamlit run src/dashboard/app.py

# Run all tests
pytest

# Run a single test file or test
pytest tests/test_trends.py
pytest tests/test_trends.py::test_increasing_trend_detected -v
```

## Architecture

This is a local-only Apple Health data analysis pipeline. Data flows in one direction:

**iPhone XML export -> Parser -> Parquet files -> Analysis engines -> Reports/Dashboard**

### Parser (`src/parser/`)
- `xml_parser.py`: Streams Apple Health `export.xml` using `lxml.etree.iterparse` (memory-efficient, clears processed elements). Splits records by metric type into separate Parquet files.
- `normalizer.py`: Converts Apple's `HKQuantityTypeIdentifier*` / `HKCategoryTypeIdentifier*` prefixes into `snake_case` metric names. Category records (e.g., sleep_analysis) keep string values; quantity records are cast to float.
- Output: one Parquet file per metric type, plus `workouts.parquet` and `activity_summary.parquet` in `data/`.

### Analysis (`src/analysis/`)
Three independent analyzers, each taking a DataFrame with `timestamp` and `value` columns:
- `trends.py`: Daily/weekly/monthly resampling, 7-day and 30-day rolling averages, linear regression slope for trend direction.
- `correlations.py`: Aligns multiple metrics to a shared daily index, computes Pearson/Spearman pairwise correlations with p-values, plus lagged Pearson correlations.
- `anomalies.py`: Rolling z-score anomaly detection with severity levels (info >= 2.0, warning >= 2.5, alert >= 3.0).

### Reports (`src/reports/`)
- `generator.py`: Loads Parquet files, runs all three analyzers, produces a self-contained HTML report with Plotly charts (trend lines, correlation heatmap, anomaly table). Skips `workouts` and `activity_summary` files.
- `__main__.py`: CLI with `--last`, `--start`/`--end`, `--metrics`, `--output`, `--no-open` flags.

### Dashboard (`src/dashboard/`)
- `app.py`: Streamlit app with sidebar navigation. Pages are lazily imported.
- `pages/`: Overview, Trends, Correlations, Anomalies, Data Explorer -- each renders its own Streamlit page using the analysis modules.

## Key Conventions

- All imports use `src.` prefix (run from project root).
- Parsed Parquet DataFrames have columns: `timestamp`, `end_timestamp`, `value`, `unit`, `source_name`, `device`.
- Metric names are snake_case derived from Apple's HealthKit identifiers (e.g., `HKQuantityTypeIdentifierHeartRate` -> `heart_rate`).
- Tests use a fixture XML file at `tests/fixtures/sample_export.xml` and write to temp directories.
- `exports/`, `data/`, `output/` are gitignored -- they contain personal health data or generated artifacts.
