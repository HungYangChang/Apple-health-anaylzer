# Apple Health Analyzer

Analyze and visualize your Apple Health data locally. Export from your iPhone, parse the XML, generate reports, and explore an interactive dashboard -- all on your own machine with no data leaving your computer.

## Quick Start

### 1. Export Your Data

On your iPhone: **Health app > Profile picture > Export All Health Data**. Transfer the resulting `export.zip` to your computer and unzip it into the `exports/` directory.

### 2. Set Up the Environment

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Parse the Export

```bash
python -m src.parser.parse_export exports/apple_health_export/export.xml
```

This converts the raw XML into efficient Parquet files stored in `data/`.

### 4. Generate Reports

```bash
python -m src.reports.generate
```

Reports (HTML with interactive Plotly charts) are written to `output/`.

### 5. Launch the Dashboard

```bash
streamlit run src/dashboard/app.py
```

Opens an interactive Streamlit dashboard in your browser for exploring trends, comparing metrics, and drilling into daily detail.

## Project Structure

```
src/
  parser/       - XML parsing and Parquet conversion
  analysis/     - Statistical analysis and trend detection
  reports/      - HTML/Plotly report generation
  dashboard/    - Streamlit interactive dashboard
    pages/      - Dashboard sub-pages
tests/          - Test suite
exports/        - Place your Apple Health export here (git-ignored)
data/           - Parsed Parquet files (git-ignored)
output/         - Generated reports (git-ignored)
```

## Privacy

All processing happens locally. The `exports/`, `data/`, and `output/` directories are git-ignored to prevent accidental commits of personal health data.
