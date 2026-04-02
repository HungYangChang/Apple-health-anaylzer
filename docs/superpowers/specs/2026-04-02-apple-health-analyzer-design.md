# Apple Health Analyzer -- Design Spec

## Overview

A Python tool that imports Apple Health export data (especially Apple Watch metrics), performs deep analysis (trends, correlations, anomaly detection), and presents results via CLI-generated HTML reports and an interactive Streamlit dashboard.

## Goals

- Simple user workflow: drop `export.xml`, run a command, get insights
- Comprehensive coverage: parse every metric type in the Apple Health export
- Deep analysis: trends over time, cross-metric correlations, anomaly detection
- Privacy-first: all user data stays local and is gitignored

## Non-Goals

- Real-time sync with Apple Health (not possible without iOS app)
- Cloud storage or remote access
- Mobile app

## Tech Stack

- **Language**: Python 3.11+
- **Data**: pandas, pyarrow (Parquet storage)
- **XML parsing**: lxml (streaming iterparse for large files)
- **Analysis**: numpy, scipy (statistics, correlations, anomaly detection)
- **Visualization**: Plotly (interactive charts in reports and dashboard)
- **Dashboard**: Streamlit
- **Reports**: HTML with embedded Plotly charts

## Project Structure

```
Apple-health-analyzer/
├── src/
│   ├── __init__.py
│   ├── parser/
│   │   ├── __init__.py
│   │   ├── xml_parser.py       # Streaming XML parser
│   │   ├── normalizer.py       # Normalize records to common schema
│   │   └── __main__.py         # CLI entry: python -m src.parser
│   ├── analysis/
│   │   ├── __init__.py
│   │   ├── trends.py           # Trend analysis (aggregates, rolling averages)
│   │   ├── correlations.py     # Cross-metric correlation analysis
│   │   └── anomalies.py        # Anomaly detection
│   ├── reports/
│   │   ├── __init__.py
│   │   ├── generator.py        # HTML report builder
│   │   └── __main__.py         # CLI entry: python -m src.reports
│   └── dashboard/
│       ├── __init__.py
│       ├── app.py              # Streamlit entry point
│       └── pages/
│           ├── overview.py     # Key stats + sparklines
│           ├── trends.py       # Metric trend explorer
│           ├── correlations.py # Correlation heatmap + scatter
│           ├── anomalies.py    # Anomaly timeline
│           └── explorer.py     # Raw data browser
├── data/                       # Parsed Parquet files (gitignored)
├── exports/                    # User places export.xml here (gitignored)
├── output/                     # Generated reports (gitignored)
├── tests/
│   ├── __init__.py
│   ├── test_parser.py
│   ├── test_trends.py
│   ├── test_correlations.py
│   └── test_anomalies.py
├── requirements.txt
├── .gitignore
└── README.md
```

## User Workflow

1. On iPhone: Health app > Profile picture > Export All Health Data
2. Unzip the downloaded archive
3. Place `export.xml` into the `exports/` folder
4. Run `python -m src.parser` -- parses XML into Parquet files in `data/`
5. Run `python -m src.reports` -- generates HTML report in `output/`
6. Run `streamlit run src/dashboard/app.py` -- launches interactive dashboard

## Data Privacy

All user data directories are gitignored:
- `exports/` -- raw Apple Health export
- `data/` -- parsed Parquet files
- `output/` -- generated reports

Only source code, tests, and documentation are committed.

---

## Layer 1: Parser

### Input

Apple Health `export.xml` containing:
- `<Record>` elements -- individual health measurements (heart rate, steps, sleep, etc.)
- `<Workout>` elements -- exercise sessions
- `<ActivitySummary>` elements -- daily activity ring data

### Parsing Strategy

- Use `lxml.etree.iterparse()` for memory-efficient streaming (export files can exceed 1GB)
- Auto-discover every `HKQuantityTypeIdentifier` and `HKCategoryTypeIdentifier` present in the file -- no hardcoded metric list
- Process elements in a single pass, grouping by type

### Output Schema

**Records** (one Parquet file per metric type, e.g., `data/heart_rate.parquet`):

| Column | Type | Description |
|--------|------|-------------|
| timestamp | datetime64 | Start date of the record |
| end_timestamp | datetime64 | End date (if different from start) |
| value | float64 | Numeric value of the measurement |
| unit | string | Unit of measurement |
| source_name | string | App/device that recorded the data |
| device | string | Device model (if available) |

**Workouts** (`data/workouts.parquet`):

| Column | Type | Description |
|--------|------|-------------|
| start_time | datetime64 | Workout start |
| end_time | datetime64 | Workout end |
| workout_type | string | Type (running, cycling, swimming, etc.) |
| duration_minutes | float64 | Duration in minutes |
| energy_burned_kcal | float64 | Active calories burned |
| distance_km | float64 | Distance covered (if applicable) |
| source_name | string | App that recorded the workout |

**Activity Summaries** (`data/activity_summary.parquet`):

| Column | Type | Description |
|--------|------|-------------|
| date | date | Summary date |
| active_energy_burned | float64 | Active calories |
| exercise_minutes | float64 | Exercise ring minutes |
| stand_hours | int | Stand ring hours |

### Metric Name Mapping

Apple uses verbose identifiers (e.g., `HKQuantityTypeIdentifierHeartRate`). The parser strips the prefix and converts to snake_case for file names:
- `HKQuantityTypeIdentifierHeartRate` -> `heart_rate.parquet`
- `HKQuantityTypeIdentifierVO2Max` -> `vo2_max.parquet`
- `HKCategoryTypeIdentifierSleepAnalysis` -> `sleep_analysis.parquet`

### Re-parsing

Running the parser again overwrites all files in `data/`. This is intentional -- the export is the source of truth.

---

## Layer 2: Analysis

Three independent analyzers, each consuming Parquet files and returning structured results (DataFrames + summary dicts).

### Trend Analyzer (`analysis/trends.py`)

**Input**: Any metric's Parquet file + time range

**Processing**:
- Resample to daily/weekly/monthly aggregates (mean, min, max, count)
- Compute rolling averages: 7-day and 30-day windows
- Period-over-period comparison: current vs previous period (week, month, year)
- Calculate overall trend direction and magnitude (linear regression slope)

**Output**:
- DataFrame with aggregated time series
- Summary dict: current value, period change (%), trend direction, min/max in range

### Correlation Analyzer (`analysis/correlations.py`)

**Input**: Multiple metrics' Parquet files, aligned by date

**Processing**:
- Align metrics by day (daily averages) to create a correlation matrix
- Compute both Pearson (linear) and Spearman (monotonic) correlations
- Compute lagged correlations (1-3 day offsets) for delayed effects
- Rank all pairs by absolute correlation strength

**Output**:
- Correlation matrix DataFrame
- Top N strongest correlations with descriptions
- Lagged correlation results where significant

### Anomaly Detector (`analysis/anomalies.py`)

**Input**: Any metric's Parquet file

**Processing**:
- Compute rolling mean and standard deviation (30-day window)
- Flag readings beyond 2 standard deviations as anomalies
- Context-aware: exclude workout periods when evaluating resting metrics (using workout data for context)
- Cluster nearby anomalies into episodes
- Assign severity: info (2-2.5 SD), warning (2.5-3 SD), alert (3+ SD)

**Output**:
- DataFrame of anomalies: timestamp, metric, value, expected range, severity
- Summary: count by severity, most affected metrics, notable clusters

---

## Layer 3: Output

### CLI Reports (`reports/generator.py`)

**Generated report**: Single HTML file with embedded Plotly charts (no external dependencies to view).

**Sections**:
1. **Executive Summary** -- Key health stats, notable changes, anomaly count
2. **Trends** -- Time-series charts for each metric with rolling averages
3. **Correlations** -- Top 10 strongest correlations with scatter plots
4. **Anomalies** -- Chronological log with severity badges

**CLI options**:
- `--start YYYY-MM-DD` / `--end YYYY-MM-DD` -- date range filter
- `--last 90d` -- shorthand for recent period
- `--metrics heart_rate,sleep,vo2_max` -- filter to specific metrics (default: all)
- `--output path/to/report.html` -- custom output path (default: `output/report_YYYY-MM-DD.html`)

### Streamlit Dashboard (`dashboard/app.py`)

**Pages**:

1. **Overview** -- Stat cards (current VO2 max, avg resting HR, avg sleep duration, etc.) with sparklines showing 30-day trends. Quick health snapshot.

2. **Trends** -- Dropdown to select any metric, date range picker, interactive Plotly time-series with 7-day and 30-day rolling averages overlaid. Period comparison toggle.

3. **Correlations** -- Interactive heatmap of all metric correlations. Click any cell to see the scatter plot for that pair. Toggle between Pearson/Spearman. Lagged correlation view.

4. **Anomalies** -- Timeline visualization of all anomalies. Filter by severity and metric. Click any anomaly to see surrounding context (values before/after).

5. **Data Explorer** -- Searchable table of raw data. Filter by date range, metric type, source device. Export filtered selection as CSV.

---

## Dependencies

```
# requirements.txt
lxml>=4.9.0
pandas>=2.0.0
pyarrow>=14.0.0
numpy>=1.24.0
scipy>=1.11.0
plotly>=5.18.0
streamlit>=1.30.0
```

---

## Testing Strategy

- **Parser tests**: Use a small, hand-crafted XML fixture (~50 records across 5 metric types). Verify correct extraction, normalization, and Parquet output.
- **Analysis tests**: Use synthetic DataFrames with known properties (known trends, planted correlations, injected anomalies). Verify each analyzer produces expected results.
- **Integration test**: Parse a small fixture XML end-to-end, run all analyzers, verify report generation completes without error.
- Test framework: pytest
