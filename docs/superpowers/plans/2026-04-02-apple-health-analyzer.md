# Apple Health Analyzer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Python tool that parses Apple Health XML exports and provides deep analysis (trends, correlations, anomaly detection) via CLI reports and a Streamlit dashboard.

**Architecture:** Four-layer modular design -- parser (streaming XML to Parquet), analysis (trends/correlations/anomalies as independent modules), reports (CLI HTML generation with Plotly), dashboard (Streamlit multi-page app). All layers communicate through Parquet files and DataFrames.

**Tech Stack:** Python 3.11+, lxml, pandas, pyarrow, numpy, scipy, plotly, streamlit, pytest

---

## File Structure

```
Apple-health-anaylzer/
├── src/
│   ├── __init__.py
│   ├── parser/
│   │   ├── __init__.py
│   │   ├── xml_parser.py         # Streaming XML parser (iterparse)
│   │   ├── normalizer.py         # HK identifier -> snake_case, schema normalization
│   │   └── __main__.py           # CLI entry: python -m src.parser
│   ├── analysis/
│   │   ├── __init__.py
│   │   ├── trends.py             # Trend analysis (resample, rolling avg, slopes)
│   │   ├── correlations.py       # Cross-metric Pearson/Spearman + lagged
│   │   └── anomalies.py          # Z-score anomaly detection + severity
│   ├── reports/
│   │   ├── __init__.py
│   │   ├── generator.py          # HTML report builder with embedded Plotly
│   │   └── __main__.py           # CLI entry: python -m src.reports
│   └── dashboard/
│       ├── __init__.py
│       ├── app.py                # Streamlit entry point + page config
│       └── pages/
│           ├── __init__.py
│           ├── overview.py       # Key stats cards + sparklines
│           ├── trends.py         # Metric trend explorer
│           ├── correlations.py   # Correlation heatmap + scatter
│           ├── anomalies.py      # Anomaly timeline
│           └── explorer.py       # Raw data browser + CSV export
├── data/                         # Parsed Parquet files (gitignored)
├── exports/                      # User drops export.xml here (gitignored)
├── output/                       # Generated reports (gitignored)
├── tests/
│   ├── __init__.py
│   ├── fixtures/
│   │   └── sample_export.xml     # Hand-crafted test XML (~50 records)
│   ├── test_normalizer.py
│   ├── test_xml_parser.py
│   ├── test_trends.py
│   ├── test_correlations.py
│   ├── test_anomalies.py
│   └── test_generator.py
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Task 1: Project Scaffolding

**Files:**
- Create: `.gitignore`
- Create: `requirements.txt`
- Create: `README.md`
- Create: `src/__init__.py`
- Create: `src/parser/__init__.py`
- Create: `src/analysis/__init__.py`
- Create: `src/reports/__init__.py`
- Create: `src/dashboard/__init__.py`
- Create: `src/dashboard/pages/__init__.py`
- Create: `tests/__init__.py`
- Create: `tests/fixtures/` (directory)

- [ ] **Step 1: Create `.gitignore`**

```gitignore
# User data - NEVER commit
exports/
data/
output/

# Python
__pycache__/
*.py[cod]
*$py.class
*.egg-info/
dist/
build/
.eggs/
*.egg

# Virtual environment
venv/
.venv/
env/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db
```

- [ ] **Step 2: Create `requirements.txt`**

```
lxml>=4.9.0
pandas>=2.0.0
pyarrow>=14.0.0
numpy>=1.24.0
scipy>=1.11.0
plotly>=5.18.0
streamlit>=1.30.0
pytest>=7.4.0
```

- [ ] **Step 3: Create `README.md`**

```markdown
# Apple Health Analyzer

Analyze your Apple Health data with deep insights -- trends, correlations, and anomaly detection.

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage

### 1. Export your data

On your iPhone: **Health app > Profile picture > Export All Health Data**

Unzip the downloaded archive and place `export.xml` into the `exports/` folder.

### 2. Parse the data

```bash
python -m src.parser
```

This reads `exports/export.xml` and creates Parquet files in `data/`.

### 3. Generate a report

```bash
python -m src.reports
```

Options:
- `--start 2024-01-01` -- filter start date
- `--end 2024-12-31` -- filter end date
- `--last 90d` -- shorthand for recent period
- `--metrics heart_rate,sleep_analysis` -- specific metrics only

Opens `output/report_YYYY-MM-DD.html` in your browser.

### 4. Launch the dashboard

```bash
streamlit run src/dashboard/app.py
```

## Data Privacy

All personal health data stays on your machine. The `exports/`, `data/`, and `output/` directories are gitignored.
```

- [ ] **Step 4: Create all `__init__.py` files and directories**

Create empty `__init__.py` files:
- `src/__init__.py`
- `src/parser/__init__.py`
- `src/analysis/__init__.py`
- `src/reports/__init__.py`
- `src/dashboard/__init__.py`
- `src/dashboard/pages/__init__.py`
- `tests/__init__.py`

Create empty directories with `.gitkeep`:
- `exports/.gitkeep`
- `data/.gitkeep`
- `output/.gitkeep`
- `tests/fixtures/` (directory only, fixture created in Task 2)

- [ ] **Step 5: Install dependencies**

Run: `python -m venv venv && source venv/bin/activate && pip install -r requirements.txt`

- [ ] **Step 6: Commit**

```bash
git add .gitignore requirements.txt README.md src/ tests/__init__.py exports/.gitkeep data/.gitkeep output/.gitkeep
git commit -m "chore: scaffold project structure with dependencies and gitignore"
```

---

## Task 2: Test XML Fixture

**Files:**
- Create: `tests/fixtures/sample_export.xml`

- [ ] **Step 1: Create the test XML fixture**

This fixture has ~50 records across multiple metric types, 2 workouts, and 2 activity summaries. It uses real Apple Health XML structure.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE HealthData [
<!ATTLIST Record type CDATA "">
<!ATTLIST Record unit CDATA "">
<!ATTLIST Record value CDATA "">
<!ATTLIST Record sourceName CDATA "">
<!ATTLIST Record startDate CDATA "">
<!ATTLIST Record endDate CDATA "">
<!ATTLIST Record device CDATA "">
<!ATTLIST Record creationDate CDATA "">
<!ATTLIST Workout workoutActivityType CDATA "">
<!ATTLIST Workout duration CDATA "">
<!ATTLIST Workout durationUnit CDATA "">
<!ATTLIST Workout totalDistance CDATA "">
<!ATTLIST Workout totalDistanceUnit CDATA "">
<!ATTLIST Workout totalEnergyBurned CDATA "">
<!ATTLIST Workout totalEnergyBurnedUnit CDATA "">
<!ATTLIST Workout sourceName CDATA "">
<!ATTLIST Workout startDate CDATA "">
<!ATTLIST Workout endDate CDATA "">
<!ATTLIST ActivitySummary dateComponents CDATA "">
<!ATTLIST ActivitySummary activeEnergyBurned CDATA "">
<!ATTLIST ActivitySummary activeEnergyBurnedGoal CDATA "">
<!ATTLIST ActivitySummary activeEnergyBurnedUnit CDATA "">
<!ATTLIST ActivitySummary appleMoveMinutes CDATA "">
<!ATTLIST ActivitySummary appleMoveMinutesGoal CDATA "">
<!ATTLIST ActivitySummary appleExerciseTime CDATA "">
<!ATTLIST ActivitySummary appleExerciseTimeGoal CDATA "">
<!ATTLIST ActivitySummary appleStandHours CDATA "">
<!ATTLIST ActivitySummary appleStandHoursGoal CDATA "">
]>
<HealthData locale="en_US">
 <ExportDate value="2025-01-15 10:30:00 -0800"/>

 <!-- Heart Rate: 10 records over 5 days -->
 <Record type="HKQuantityTypeIdentifierHeartRate" sourceName="Apple Watch" unit="count/min" creationDate="2025-01-10 08:00:00 -0800" startDate="2025-01-10 08:00:00 -0800" endDate="2025-01-10 08:00:05 -0800" value="65" device="&lt;&lt;HKDevice: Apple Watch&gt;&gt;"/>
 <Record type="HKQuantityTypeIdentifierHeartRate" sourceName="Apple Watch" unit="count/min" creationDate="2025-01-10 12:00:00 -0800" startDate="2025-01-10 12:00:00 -0800" endDate="2025-01-10 12:00:05 -0800" value="72" device="&lt;&lt;HKDevice: Apple Watch&gt;&gt;"/>
 <Record type="HKQuantityTypeIdentifierHeartRate" sourceName="Apple Watch" unit="count/min" creationDate="2025-01-11 08:00:00 -0800" startDate="2025-01-11 08:00:00 -0800" endDate="2025-01-11 08:00:05 -0800" value="63" device="&lt;&lt;HKDevice: Apple Watch&gt;&gt;"/>
 <Record type="HKQuantityTypeIdentifierHeartRate" sourceName="Apple Watch" unit="count/min" creationDate="2025-01-11 14:00:00 -0800" startDate="2025-01-11 14:00:00 -0800" endDate="2025-01-11 14:00:05 -0800" value="78" device="&lt;&lt;HKDevice: Apple Watch&gt;&gt;"/>
 <Record type="HKQuantityTypeIdentifierHeartRate" sourceName="Apple Watch" unit="count/min" creationDate="2025-01-12 09:00:00 -0800" startDate="2025-01-12 09:00:00 -0800" endDate="2025-01-12 09:00:05 -0800" value="68" device="&lt;&lt;HKDevice: Apple Watch&gt;&gt;"/>
 <Record type="HKQuantityTypeIdentifierHeartRate" sourceName="Apple Watch" unit="count/min" creationDate="2025-01-12 18:00:00 -0800" startDate="2025-01-12 18:00:00 -0800" endDate="2025-01-12 18:00:05 -0800" value="75" device="&lt;&lt;HKDevice: Apple Watch&gt;&gt;"/>
 <Record type="HKQuantityTypeIdentifierHeartRate" sourceName="Apple Watch" unit="count/min" creationDate="2025-01-13 07:30:00 -0800" startDate="2025-01-13 07:30:00 -0800" endDate="2025-01-13 07:30:05 -0800" value="61" device="&lt;&lt;HKDevice: Apple Watch&gt;&gt;"/>
 <Record type="HKQuantityTypeIdentifierHeartRate" sourceName="Apple Watch" unit="count/min" creationDate="2025-01-13 15:00:00 -0800" startDate="2025-01-13 15:00:00 -0800" endDate="2025-01-13 15:00:05 -0800" value="80" device="&lt;&lt;HKDevice: Apple Watch&gt;&gt;"/>
 <Record type="HKQuantityTypeIdentifierHeartRate" sourceName="Apple Watch" unit="count/min" creationDate="2025-01-14 08:00:00 -0800" startDate="2025-01-14 08:00:00 -0800" endDate="2025-01-14 08:00:05 -0800" value="66" device="&lt;&lt;HKDevice: Apple Watch&gt;&gt;"/>
 <Record type="HKQuantityTypeIdentifierHeartRate" sourceName="Apple Watch" unit="count/min" creationDate="2025-01-14 16:00:00 -0800" startDate="2025-01-14 16:00:00 -0800" endDate="2025-01-14 16:00:05 -0800" value="74" device="&lt;&lt;HKDevice: Apple Watch&gt;&gt;"/>

 <!-- Step Count: 5 records (daily) -->
 <Record type="HKQuantityTypeIdentifierStepCount" sourceName="Apple Watch" unit="count" creationDate="2025-01-10 23:59:00 -0800" startDate="2025-01-10 06:00:00 -0800" endDate="2025-01-10 23:59:00 -0800" value="8523"/>
 <Record type="HKQuantityTypeIdentifierStepCount" sourceName="Apple Watch" unit="count" creationDate="2025-01-11 23:59:00 -0800" startDate="2025-01-11 06:00:00 -0800" endDate="2025-01-11 23:59:00 -0800" value="12045"/>
 <Record type="HKQuantityTypeIdentifierStepCount" sourceName="Apple Watch" unit="count" creationDate="2025-01-12 23:59:00 -0800" startDate="2025-01-12 06:00:00 -0800" endDate="2025-01-12 23:59:00 -0800" value="6789"/>
 <Record type="HKQuantityTypeIdentifierStepCount" sourceName="Apple Watch" unit="count" creationDate="2025-01-13 23:59:00 -0800" startDate="2025-01-13 06:00:00 -0800" endDate="2025-01-13 23:59:00 -0800" value="15234"/>
 <Record type="HKQuantityTypeIdentifierStepCount" sourceName="Apple Watch" unit="count" creationDate="2025-01-14 23:59:00 -0800" startDate="2025-01-14 06:00:00 -0800" endDate="2025-01-14 23:59:00 -0800" value="9876"/>

 <!-- VO2 Max: 3 records -->
 <Record type="HKQuantityTypeIdentifierVO2Max" sourceName="Apple Watch" unit="mL/min·kg" creationDate="2025-01-10 18:00:00 -0800" startDate="2025-01-10 18:00:00 -0800" endDate="2025-01-10 18:00:00 -0800" value="42.5"/>
 <Record type="HKQuantityTypeIdentifierVO2Max" sourceName="Apple Watch" unit="mL/min·kg" creationDate="2025-01-12 18:00:00 -0800" startDate="2025-01-12 18:00:00 -0800" endDate="2025-01-12 18:00:00 -0800" value="43.1"/>
 <Record type="HKQuantityTypeIdentifierVO2Max" sourceName="Apple Watch" unit="mL/min·kg" creationDate="2025-01-14 18:00:00 -0800" startDate="2025-01-14 18:00:00 -0800" endDate="2025-01-14 18:00:00 -0800" value="43.8"/>

 <!-- Respiratory Rate: 5 records -->
 <Record type="HKQuantityTypeIdentifierRespiratoryRate" sourceName="Apple Watch" unit="count/min" creationDate="2025-01-10 03:00:00 -0800" startDate="2025-01-10 02:00:00 -0800" endDate="2025-01-10 03:00:00 -0800" value="14.5"/>
 <Record type="HKQuantityTypeIdentifierRespiratoryRate" sourceName="Apple Watch" unit="count/min" creationDate="2025-01-11 03:00:00 -0800" startDate="2025-01-11 02:00:00 -0800" endDate="2025-01-11 03:00:00 -0800" value="15.0"/>
 <Record type="HKQuantityTypeIdentifierRespiratoryRate" sourceName="Apple Watch" unit="count/min" creationDate="2025-01-12 03:00:00 -0800" startDate="2025-01-12 02:00:00 -0800" endDate="2025-01-12 03:00:00 -0800" value="14.2"/>
 <Record type="HKQuantityTypeIdentifierRespiratoryRate" sourceName="Apple Watch" unit="count/min" creationDate="2025-01-13 03:00:00 -0800" startDate="2025-01-13 02:00:00 -0800" endDate="2025-01-13 03:00:00 -0800" value="16.1"/>
 <Record type="HKQuantityTypeIdentifierRespiratoryRate" sourceName="Apple Watch" unit="count/min" creationDate="2025-01-14 03:00:00 -0800" startDate="2025-01-14 02:00:00 -0800" endDate="2025-01-14 03:00:00 -0800" value="14.8"/>

 <!-- Blood Oxygen: 5 records -->
 <Record type="HKQuantityTypeIdentifierOxygenSaturation" sourceName="Apple Watch" unit="%" creationDate="2025-01-10 04:00:00 -0800" startDate="2025-01-10 03:30:00 -0800" endDate="2025-01-10 04:00:00 -0800" value="0.97"/>
 <Record type="HKQuantityTypeIdentifierOxygenSaturation" sourceName="Apple Watch" unit="%" creationDate="2025-01-11 04:00:00 -0800" startDate="2025-01-11 03:30:00 -0800" endDate="2025-01-11 04:00:00 -0800" value="0.98"/>
 <Record type="HKQuantityTypeIdentifierOxygenSaturation" sourceName="Apple Watch" unit="%" creationDate="2025-01-12 04:00:00 -0800" startDate="2025-01-12 03:30:00 -0800" endDate="2025-01-12 04:00:00 -0800" value="0.96"/>
 <Record type="HKQuantityTypeIdentifierOxygenSaturation" sourceName="Apple Watch" unit="%" creationDate="2025-01-13 04:00:00 -0800" startDate="2025-01-13 03:30:00 -0800" endDate="2025-01-13 04:00:00 -0800" value="0.95"/>
 <Record type="HKQuantityTypeIdentifierOxygenSaturation" sourceName="Apple Watch" unit="%" creationDate="2025-01-14 04:00:00 -0800" startDate="2025-01-14 03:30:00 -0800" endDate="2025-01-14 04:00:00 -0800" value="0.97"/>

 <!-- Heart Rate Variability: 5 records -->
 <Record type="HKQuantityTypeIdentifierHeartRateVariabilitySDNN" sourceName="Apple Watch" unit="ms" creationDate="2025-01-10 07:00:00 -0800" startDate="2025-01-10 07:00:00 -0800" endDate="2025-01-10 07:01:00 -0800" value="45.2"/>
 <Record type="HKQuantityTypeIdentifierHeartRateVariabilitySDNN" sourceName="Apple Watch" unit="ms" creationDate="2025-01-11 07:00:00 -0800" startDate="2025-01-11 07:00:00 -0800" endDate="2025-01-11 07:01:00 -0800" value="52.1"/>
 <Record type="HKQuantityTypeIdentifierHeartRateVariabilitySDNN" sourceName="Apple Watch" unit="ms" creationDate="2025-01-12 07:00:00 -0800" startDate="2025-01-12 07:00:00 -0800" endDate="2025-01-12 07:01:00 -0800" value="38.7"/>
 <Record type="HKQuantityTypeIdentifierHeartRateVariabilitySDNN" sourceName="Apple Watch" unit="ms" creationDate="2025-01-13 07:00:00 -0800" startDate="2025-01-13 07:00:00 -0800" endDate="2025-01-13 07:01:00 -0800" value="55.9"/>
 <Record type="HKQuantityTypeIdentifierHeartRateVariabilitySDNN" sourceName="Apple Watch" unit="ms" creationDate="2025-01-14 07:00:00 -0800" startDate="2025-01-14 07:00:00 -0800" endDate="2025-01-14 07:01:00 -0800" value="48.3"/>

 <!-- Sleep Analysis: 5 records (category type) -->
 <Record type="HKCategoryTypeIdentifierSleepAnalysis" sourceName="Apple Watch" creationDate="2025-01-10 07:00:00 -0800" startDate="2025-01-09 23:00:00 -0800" endDate="2025-01-10 06:30:00 -0800" value="HKCategoryValueSleepAnalysisAsleepCore"/>
 <Record type="HKCategoryTypeIdentifierSleepAnalysis" sourceName="Apple Watch" creationDate="2025-01-11 07:00:00 -0800" startDate="2025-01-10 23:30:00 -0800" endDate="2025-01-11 07:00:00 -0800" value="HKCategoryValueSleepAnalysisAsleepDeep"/>
 <Record type="HKCategoryTypeIdentifierSleepAnalysis" sourceName="Apple Watch" creationDate="2025-01-12 07:00:00 -0800" startDate="2025-01-11 22:45:00 -0800" endDate="2025-01-12 06:15:00 -0800" value="HKCategoryValueSleepAnalysisAsleepREM"/>
 <Record type="HKCategoryTypeIdentifierSleepAnalysis" sourceName="Apple Watch" creationDate="2025-01-13 07:00:00 -0800" startDate="2025-01-13 00:00:00 -0800" endDate="2025-01-13 06:00:00 -0800" value="HKCategoryValueSleepAnalysisAsleepCore"/>
 <Record type="HKCategoryTypeIdentifierSleepAnalysis" sourceName="Apple Watch" creationDate="2025-01-14 07:00:00 -0800" startDate="2025-01-13 23:15:00 -0800" endDate="2025-01-14 06:45:00 -0800" value="HKCategoryValueSleepAnalysisAsleepDeep"/>

 <!-- Resting Heart Rate: 5 records -->
 <Record type="HKQuantityTypeIdentifierRestingHeartRate" sourceName="Apple Watch" unit="count/min" creationDate="2025-01-10 23:59:00 -0800" startDate="2025-01-10 00:00:00 -0800" endDate="2025-01-10 23:59:00 -0800" value="58"/>
 <Record type="HKQuantityTypeIdentifierRestingHeartRate" sourceName="Apple Watch" unit="count/min" creationDate="2025-01-11 23:59:00 -0800" startDate="2025-01-11 00:00:00 -0800" endDate="2025-01-11 23:59:00 -0800" value="56"/>
 <Record type="HKQuantityTypeIdentifierRestingHeartRate" sourceName="Apple Watch" unit="count/min" creationDate="2025-01-12 23:59:00 -0800" startDate="2025-01-12 00:00:00 -0800" endDate="2025-01-12 23:59:00 -0800" value="59"/>
 <Record type="HKQuantityTypeIdentifierRestingHeartRate" sourceName="Apple Watch" unit="count/min" creationDate="2025-01-13 23:59:00 -0800" startDate="2025-01-13 00:00:00 -0800" endDate="2025-01-13 23:59:00 -0800" value="55"/>
 <Record type="HKQuantityTypeIdentifierRestingHeartRate" sourceName="Apple Watch" unit="count/min" creationDate="2025-01-14 23:59:00 -0800" startDate="2025-01-14 00:00:00 -0800" endDate="2025-01-14 23:59:00 -0800" value="57"/>

 <!-- Active Energy Burned: 5 records -->
 <Record type="HKQuantityTypeIdentifierActiveEnergyBurned" sourceName="Apple Watch" unit="kcal" creationDate="2025-01-10 23:59:00 -0800" startDate="2025-01-10 00:00:00 -0800" endDate="2025-01-10 23:59:00 -0800" value="485"/>
 <Record type="HKQuantityTypeIdentifierActiveEnergyBurned" sourceName="Apple Watch" unit="kcal" creationDate="2025-01-11 23:59:00 -0800" startDate="2025-01-11 00:00:00 -0800" endDate="2025-01-11 23:59:00 -0800" value="620"/>
 <Record type="HKQuantityTypeIdentifierActiveEnergyBurned" sourceName="Apple Watch" unit="kcal" creationDate="2025-01-12 23:59:00 -0800" startDate="2025-01-12 00:00:00 -0800" endDate="2025-01-12 23:59:00 -0800" value="380"/>
 <Record type="HKQuantityTypeIdentifierActiveEnergyBurned" sourceName="Apple Watch" unit="kcal" creationDate="2025-01-13 23:59:00 -0800" startDate="2025-01-13 00:00:00 -0800" endDate="2025-01-13 23:59:00 -0800" value="710"/>
 <Record type="HKQuantityTypeIdentifierActiveEnergyBurned" sourceName="Apple Watch" unit="kcal" creationDate="2025-01-14 23:59:00 -0800" startDate="2025-01-14 00:00:00 -0800" endDate="2025-01-14 23:59:00 -0800" value="520"/>

 <!-- Workouts: 2 records -->
 <Workout workoutActivityType="HKWorkoutActivityTypeRunning" duration="32.5" durationUnit="min" totalDistance="5.2" totalDistanceUnit="km" totalEnergyBurned="320" totalEnergyBurnedUnit="kcal" sourceName="Apple Watch" startDate="2025-01-11 07:00:00 -0800" endDate="2025-01-11 07:32:30 -0800"/>
 <Workout workoutActivityType="HKWorkoutActivityTypeCycling" duration="45.0" durationUnit="min" totalDistance="15.8" totalDistanceUnit="km" totalEnergyBurned="280" totalEnergyBurnedUnit="kcal" sourceName="Apple Watch" startDate="2025-01-13 17:00:00 -0800" endDate="2025-01-13 17:45:00 -0800"/>

 <!-- Activity Summaries: 5 records -->
 <ActivitySummary dateComponents="2025-01-10" activeEnergyBurned="485" activeEnergyBurnedGoal="500" activeEnergyBurnedUnit="kcal" appleExerciseTime="28" appleExerciseTimeGoal="30" appleStandHours="10" appleStandHoursGoal="12"/>
 <ActivitySummary dateComponents="2025-01-11" activeEnergyBurned="620" activeEnergyBurnedGoal="500" activeEnergyBurnedUnit="kcal" appleExerciseTime="45" appleExerciseTimeGoal="30" appleStandHours="12" appleStandHoursGoal="12"/>
 <ActivitySummary dateComponents="2025-01-12" activeEnergyBurned="380" activeEnergyBurnedGoal="500" activeEnergyBurnedUnit="kcal" appleExerciseTime="15" appleExerciseTimeGoal="30" appleStandHours="8" appleStandHoursGoal="12"/>
 <ActivitySummary dateComponents="2025-01-13" activeEnergyBurned="710" activeEnergyBurnedGoal="500" activeEnergyBurnedUnit="kcal" appleExerciseTime="55" appleExerciseTimeGoal="30" appleStandHours="14" appleStandHoursGoal="12"/>
 <ActivitySummary dateComponents="2025-01-14" activeEnergyBurned="520" activeEnergyBurnedGoal="500" activeEnergyBurnedUnit="kcal" appleExerciseTime="32" appleExerciseTimeGoal="30" appleStandHours="11" appleStandHoursGoal="12"/>

</HealthData>
```

- [ ] **Step 2: Commit**

```bash
git add tests/fixtures/sample_export.xml
git commit -m "test: add sample Apple Health XML fixture with 50+ records"
```

---

## Task 3: Normalizer Module

**Files:**
- Create: `src/parser/normalizer.py`
- Create: `tests/test_normalizer.py`

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_normalizer.py
from src.parser.normalizer import normalize_type_identifier, normalize_record, normalize_workout, normalize_activity_summary


class TestNormalizeTypeIdentifier:
    def test_quantity_type(self):
        assert normalize_type_identifier("HKQuantityTypeIdentifierHeartRate") == "heart_rate"

    def test_category_type(self):
        assert normalize_type_identifier("HKCategoryTypeIdentifierSleepAnalysis") == "sleep_analysis"

    def test_vo2max(self):
        assert normalize_type_identifier("HKQuantityTypeIdentifierVO2Max") == "vo2_max"

    def test_hrv(self):
        assert normalize_type_identifier("HKQuantityTypeIdentifierHeartRateVariabilitySDNN") == "heart_rate_variability_sdnn"

    def test_workout_type(self):
        assert normalize_type_identifier("HKWorkoutActivityTypeRunning") == "running"

    def test_unknown_prefix(self):
        assert normalize_type_identifier("SomeOtherIdentifier") == "some_other_identifier"


class TestNormalizeRecord:
    def test_quantity_record(self):
        attribs = {
            "type": "HKQuantityTypeIdentifierHeartRate",
            "sourceName": "Apple Watch",
            "unit": "count/min",
            "value": "72",
            "startDate": "2025-01-10 08:00:00 -0800",
            "endDate": "2025-01-10 08:00:05 -0800",
            "device": "<<HKDevice: Apple Watch>>",
            "creationDate": "2025-01-10 08:00:00 -0800",
        }
        result = normalize_record(attribs)
        assert result["metric_type"] == "heart_rate"
        assert result["value"] == 72.0
        assert result["unit"] == "count/min"
        assert result["source_name"] == "Apple Watch"
        assert result["device"] == "<<HKDevice: Apple Watch>>"
        assert result["timestamp"].year == 2025

    def test_category_record(self):
        attribs = {
            "type": "HKCategoryTypeIdentifierSleepAnalysis",
            "sourceName": "Apple Watch",
            "value": "HKCategoryValueSleepAnalysisAsleepCore",
            "startDate": "2025-01-09 23:00:00 -0800",
            "endDate": "2025-01-10 06:30:00 -0800",
            "creationDate": "2025-01-10 07:00:00 -0800",
        }
        result = normalize_record(attribs)
        assert result["metric_type"] == "sleep_analysis"
        assert result["value"] == "HKCategoryValueSleepAnalysisAsleepCore"
        assert result["unit"] is None

    def test_missing_device(self):
        attribs = {
            "type": "HKQuantityTypeIdentifierStepCount",
            "sourceName": "iPhone",
            "unit": "count",
            "value": "1000",
            "startDate": "2025-01-10 08:00:00 -0800",
            "endDate": "2025-01-10 09:00:00 -0800",
            "creationDate": "2025-01-10 09:00:00 -0800",
        }
        result = normalize_record(attribs)
        assert result["device"] is None


class TestNormalizeWorkout:
    def test_running_workout(self):
        attribs = {
            "workoutActivityType": "HKWorkoutActivityTypeRunning",
            "duration": "32.5",
            "durationUnit": "min",
            "totalDistance": "5.2",
            "totalDistanceUnit": "km",
            "totalEnergyBurned": "320",
            "totalEnergyBurnedUnit": "kcal",
            "sourceName": "Apple Watch",
            "startDate": "2025-01-11 07:00:00 -0800",
            "endDate": "2025-01-11 07:32:30 -0800",
        }
        result = normalize_workout(attribs)
        assert result["workout_type"] == "running"
        assert result["duration_minutes"] == 32.5
        assert result["distance_km"] == 5.2
        assert result["energy_burned_kcal"] == 320.0
        assert result["source_name"] == "Apple Watch"

    def test_workout_no_distance(self):
        attribs = {
            "workoutActivityType": "HKWorkoutActivityTypeYoga",
            "duration": "60",
            "durationUnit": "min",
            "totalEnergyBurned": "150",
            "totalEnergyBurnedUnit": "kcal",
            "sourceName": "Apple Watch",
            "startDate": "2025-01-11 07:00:00 -0800",
            "endDate": "2025-01-11 08:00:00 -0800",
        }
        result = normalize_workout(attribs)
        assert result["distance_km"] is None


class TestNormalizeActivitySummary:
    def test_activity_summary(self):
        attribs = {
            "dateComponents": "2025-01-10",
            "activeEnergyBurned": "485",
            "activeEnergyBurnedUnit": "kcal",
            "appleExerciseTime": "28",
            "appleExerciseTimeGoal": "30",
            "appleStandHours": "10",
            "appleStandHoursGoal": "12",
        }
        result = normalize_activity_summary(attribs)
        assert result["date"] == "2025-01-10"
        assert result["active_energy_burned"] == 485.0
        assert result["exercise_minutes"] == 28.0
        assert result["stand_hours"] == 10
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_normalizer.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'src.parser.normalizer'`

- [ ] **Step 3: Implement the normalizer**

```python
# src/parser/normalizer.py
import re
from datetime import datetime


def _camel_to_snake(name: str) -> str:
    """Convert CamelCase to snake_case, handling acronyms like VO2, SDNN."""
    # Insert underscore before uppercase letters that follow lowercase/digits
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
    # Insert underscore between consecutive uppercase followed by lowercase
    s = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", s)
    return s.lower()


def normalize_type_identifier(identifier: str) -> str:
    """Strip Apple HK prefixes and convert to snake_case.

    Examples:
        HKQuantityTypeIdentifierHeartRate -> heart_rate
        HKCategoryTypeIdentifierSleepAnalysis -> sleep_analysis
        HKWorkoutActivityTypeRunning -> running
    """
    prefixes = [
        "HKQuantityTypeIdentifier",
        "HKCategoryTypeIdentifier",
        "HKWorkoutActivityType",
        "HKDataType",
    ]
    for prefix in prefixes:
        if identifier.startswith(prefix):
            identifier = identifier[len(prefix):]
            break
    return _camel_to_snake(identifier)


def _parse_datetime(date_str: str) -> datetime:
    """Parse Apple Health date format: '2025-01-10 08:00:00 -0800'."""
    return datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S %z")


def normalize_record(attribs: dict) -> dict:
    """Normalize a <Record> element's attributes into a flat dict."""
    raw_type = attribs["type"]
    metric_type = normalize_type_identifier(raw_type)
    is_category = "HKCategoryTypeIdentifier" in raw_type

    value = attribs.get("value")
    if not is_category and value is not None:
        value = float(value)

    return {
        "metric_type": metric_type,
        "timestamp": _parse_datetime(attribs["startDate"]),
        "end_timestamp": _parse_datetime(attribs["endDate"]),
        "value": value,
        "unit": attribs.get("unit") if not is_category else None,
        "source_name": attribs.get("sourceName"),
        "device": attribs.get("device"),
    }


def normalize_workout(attribs: dict) -> dict:
    """Normalize a <Workout> element's attributes into a flat dict."""
    return {
        "workout_type": normalize_type_identifier(attribs["workoutActivityType"]),
        "start_time": _parse_datetime(attribs["startDate"]),
        "end_time": _parse_datetime(attribs["endDate"]),
        "duration_minutes": float(attribs["duration"]),
        "energy_burned_kcal": float(attribs.get("totalEnergyBurned", 0)),
        "distance_km": float(attribs["totalDistance"]) if "totalDistance" in attribs else None,
        "source_name": attribs.get("sourceName"),
    }


def normalize_activity_summary(attribs: dict) -> dict:
    """Normalize an <ActivitySummary> element's attributes into a flat dict."""
    return {
        "date": attribs["dateComponents"],
        "active_energy_burned": float(attribs.get("activeEnergyBurned", 0)),
        "exercise_minutes": float(attribs.get("appleExerciseTime", 0)),
        "stand_hours": int(attribs.get("appleStandHours", 0)),
    }
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_normalizer.py -v`
Expected: All tests PASS

- [ ] **Step 5: Commit**

```bash
git add src/parser/normalizer.py tests/test_normalizer.py
git commit -m "feat: add normalizer for Apple Health identifiers and records"
```

---

## Task 4: XML Parser Module

**Files:**
- Create: `src/parser/xml_parser.py`
- Create: `tests/test_xml_parser.py`

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_xml_parser.py
import os
import tempfile
from pathlib import Path

import pandas as pd

from src.parser.xml_parser import parse_export

FIXTURE_PATH = Path(__file__).parent / "fixtures" / "sample_export.xml"


class TestParseExport:
    def test_parses_records_to_parquet(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            parse_export(str(FIXTURE_PATH), tmpdir)
            # Should create heart_rate.parquet
            hr_path = os.path.join(tmpdir, "heart_rate.parquet")
            assert os.path.exists(hr_path)
            df = pd.read_parquet(hr_path)
            assert len(df) == 10
            assert "timestamp" in df.columns
            assert "value" in df.columns
            assert df["value"].dtype == float

    def test_parses_all_metric_types(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            parse_export(str(FIXTURE_PATH), tmpdir)
            expected_files = [
                "heart_rate.parquet",
                "step_count.parquet",
                "vo2_max.parquet",
                "respiratory_rate.parquet",
                "oxygen_saturation.parquet",
                "heart_rate_variability_sdnn.parquet",
                "sleep_analysis.parquet",
                "resting_heart_rate.parquet",
                "active_energy_burned.parquet",
            ]
            for fname in expected_files:
                assert os.path.exists(os.path.join(tmpdir, fname)), f"Missing {fname}"

    def test_parses_workouts(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            parse_export(str(FIXTURE_PATH), tmpdir)
            wk_path = os.path.join(tmpdir, "workouts.parquet")
            assert os.path.exists(wk_path)
            df = pd.read_parquet(wk_path)
            assert len(df) == 2
            assert "workout_type" in df.columns
            assert set(df["workout_type"]) == {"running", "cycling"}

    def test_parses_activity_summaries(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            parse_export(str(FIXTURE_PATH), tmpdir)
            as_path = os.path.join(tmpdir, "activity_summary.parquet")
            assert os.path.exists(as_path)
            df = pd.read_parquet(as_path)
            assert len(df) == 5
            assert "active_energy_burned" in df.columns
            assert "exercise_minutes" in df.columns
            assert "stand_hours" in df.columns

    def test_step_count_values(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            parse_export(str(FIXTURE_PATH), tmpdir)
            df = pd.read_parquet(os.path.join(tmpdir, "step_count.parquet"))
            assert list(df["value"]) == [8523.0, 12045.0, 6789.0, 15234.0, 9876.0]

    def test_sleep_analysis_has_string_values(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            parse_export(str(FIXTURE_PATH), tmpdir)
            df = pd.read_parquet(os.path.join(tmpdir, "sleep_analysis.parquet"))
            assert len(df) == 5
            assert df["value"].dtype == object  # string type
            assert "AsleepCore" in df["value"].iloc[0]
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_xml_parser.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'src.parser.xml_parser'`

- [ ] **Step 3: Implement the XML parser**

```python
# src/parser/xml_parser.py
import os
from collections import defaultdict

import pandas as pd
from lxml import etree

from src.parser.normalizer import (
    normalize_activity_summary,
    normalize_record,
    normalize_type_identifier,
    normalize_workout,
)


def parse_export(xml_path: str, output_dir: str) -> dict[str, int]:
    """Parse Apple Health export.xml and write Parquet files to output_dir.

    Uses streaming iterparse for memory efficiency on large exports.

    Returns a dict mapping metric names to record counts.
    """
    os.makedirs(output_dir, exist_ok=True)

    records_by_type: dict[str, list[dict]] = defaultdict(list)
    workouts: list[dict] = []
    activity_summaries: list[dict] = []

    context = etree.iterparse(xml_path, events=("end",), tag=("Record", "Workout", "ActivitySummary"))

    for event, elem in context:
        if elem.tag == "Record":
            normalized = normalize_record(dict(elem.attrib))
            metric_type = normalized.pop("metric_type")
            records_by_type[metric_type].append(normalized)

        elif elem.tag == "Workout":
            workouts.append(normalize_workout(dict(elem.attrib)))

        elif elem.tag == "ActivitySummary":
            activity_summaries.append(normalize_activity_summary(dict(elem.attrib)))

        # Free memory
        elem.clear()
        while elem.getprevious() is not None:
            del elem.getparent()[0]

    counts = {}

    # Write each metric type to its own Parquet file
    for metric_type, records in records_by_type.items():
        df = pd.DataFrame(records)
        df.to_parquet(os.path.join(output_dir, f"{metric_type}.parquet"), index=False)
        counts[metric_type] = len(records)

    # Write workouts
    if workouts:
        df = pd.DataFrame(workouts)
        df.to_parquet(os.path.join(output_dir, "workouts.parquet"), index=False)
        counts["workouts"] = len(workouts)

    # Write activity summaries
    if activity_summaries:
        df = pd.DataFrame(activity_summaries)
        df.to_parquet(os.path.join(output_dir, "activity_summary.parquet"), index=False)
        counts["activity_summary"] = len(activity_summaries)

    return counts
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_xml_parser.py -v`
Expected: All tests PASS

- [ ] **Step 5: Commit**

```bash
git add src/parser/xml_parser.py tests/test_xml_parser.py
git commit -m "feat: add streaming XML parser for Apple Health exports"
```

---

## Task 5: Parser CLI Entry Point

**Files:**
- Create: `src/parser/__main__.py`

- [ ] **Step 1: Implement the CLI entry point**

```python
# src/parser/__main__.py
import os
import sys
import time

from src.parser.xml_parser import parse_export

DEFAULT_EXPORT_PATH = os.path.join("exports", "export.xml")
DEFAULT_OUTPUT_DIR = "data"


def main():
    export_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_EXPORT_PATH

    if not os.path.exists(export_path):
        print(f"Error: Export file not found at '{export_path}'")
        print("Please place your Apple Health export.xml in the exports/ folder.")
        print("  On iPhone: Health app > Profile > Export All Health Data")
        sys.exit(1)

    print(f"Parsing {export_path}...")
    start = time.time()
    counts = parse_export(export_path, DEFAULT_OUTPUT_DIR)
    elapsed = time.time() - start

    print(f"\nDone in {elapsed:.1f}s. Parsed {sum(counts.values())} records across {len(counts)} metric types:")
    for metric, count in sorted(counts.items()):
        print(f"  {metric}: {count:,} records")
    print(f"\nData saved to {DEFAULT_OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Test manually (smoke test)**

Run: `python -m src.parser tests/fixtures/sample_export.xml`
Expected: Output listing all metric types with record counts, data saved to `data/`

- [ ] **Step 3: Commit**

```bash
git add src/parser/__main__.py
git commit -m "feat: add parser CLI entry point"
```

---

## Task 6: Trend Analyzer

**Files:**
- Create: `src/analysis/trends.py`
- Create: `tests/test_trends.py`

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_trends.py
import numpy as np
import pandas as pd
import pytest

from src.analysis.trends import analyze_trends


@pytest.fixture
def sample_metric_df():
    """30 days of synthetic heart rate data with an upward trend."""
    dates = pd.date_range("2025-01-01", periods=30, freq="D", tz="UTC")
    # Base 65, slight upward trend (+0.2/day), some noise
    rng = np.random.default_rng(42)
    values = 65 + np.arange(30) * 0.2 + rng.normal(0, 2, 30)
    return pd.DataFrame({
        "timestamp": dates,
        "value": values,
        "unit": "count/min",
        "source_name": "Apple Watch",
        "device": None,
        "end_timestamp": dates,
    })


class TestAnalyzeTrends:
    def test_returns_daily_aggregates(self, sample_metric_df):
        result = analyze_trends(sample_metric_df)
        assert "daily" in result
        assert len(result["daily"]) == 30

    def test_returns_weekly_aggregates(self, sample_metric_df):
        result = analyze_trends(sample_metric_df)
        assert "weekly" in result
        assert len(result["weekly"]) >= 4

    def test_returns_monthly_aggregates(self, sample_metric_df):
        result = analyze_trends(sample_metric_df)
        assert "monthly" in result
        assert len(result["monthly"]) >= 1

    def test_rolling_averages(self, sample_metric_df):
        result = analyze_trends(sample_metric_df)
        daily = result["daily"]
        assert "rolling_7d" in daily.columns
        assert "rolling_30d" in daily.columns
        # First 6 days of 7d rolling should be NaN
        assert daily["rolling_7d"].isna().sum() == 6

    def test_summary_contains_expected_keys(self, sample_metric_df):
        result = analyze_trends(sample_metric_df)
        summary = result["summary"]
        assert "current_value" in summary
        assert "trend_direction" in summary
        assert "trend_slope" in summary
        assert "period_change_pct" in summary
        assert "min_value" in summary
        assert "max_value" in summary

    def test_detects_upward_trend(self, sample_metric_df):
        result = analyze_trends(sample_metric_df)
        assert result["summary"]["trend_direction"] == "increasing"
        assert result["summary"]["trend_slope"] > 0

    def test_date_range_filter(self, sample_metric_df):
        result = analyze_trends(
            sample_metric_df,
            start_date="2025-01-10",
            end_date="2025-01-20",
        )
        assert len(result["daily"]) == 11

    def test_empty_dataframe(self):
        empty_df = pd.DataFrame(columns=["timestamp", "value", "unit", "source_name", "device", "end_timestamp"])
        result = analyze_trends(empty_df)
        assert len(result["daily"]) == 0
        assert result["summary"]["current_value"] is None
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_trends.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'src.analysis.trends'`

- [ ] **Step 3: Implement the trend analyzer**

```python
# src/analysis/trends.py
from typing import Any

import numpy as np
import pandas as pd


def analyze_trends(
    df: pd.DataFrame,
    start_date: str | None = None,
    end_date: str | None = None,
) -> dict[str, Any]:
    """Analyze trends in a metric DataFrame.

    Args:
        df: DataFrame with columns: timestamp, value, unit, source_name, device, end_timestamp
        start_date: Optional start date filter (YYYY-MM-DD)
        end_date: Optional end date filter (YYYY-MM-DD)

    Returns:
        Dict with keys: daily, weekly, monthly (DataFrames), summary (dict)
    """
    if df.empty:
        return {
            "daily": pd.DataFrame(),
            "weekly": pd.DataFrame(),
            "monthly": pd.DataFrame(),
            "summary": {
                "current_value": None,
                "trend_direction": None,
                "trend_slope": None,
                "period_change_pct": None,
                "min_value": None,
                "max_value": None,
            },
        }

    df = df.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)

    # Filter by date range
    if start_date:
        df = df[df["timestamp"] >= pd.Timestamp(start_date, tz="UTC")]
    if end_date:
        df = df[df["timestamp"] <= pd.Timestamp(end_date, tz="UTC").replace(hour=23, minute=59, second=59)]

    # Ensure numeric values
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna(subset=["value"])

    df = df.set_index("timestamp").sort_index()

    # Daily aggregates
    daily = df["value"].resample("D").agg(["mean", "min", "max", "count"]).dropna(subset=["mean"])
    daily.columns = ["mean", "min", "max", "count"]
    daily["rolling_7d"] = daily["mean"].rolling(window=7).mean()
    daily["rolling_30d"] = daily["mean"].rolling(window=30).mean()

    # Weekly aggregates
    weekly = df["value"].resample("W").agg(["mean", "min", "max", "count"]).dropna(subset=["mean"])
    weekly.columns = ["mean", "min", "max", "count"]

    # Monthly aggregates
    monthly = df["value"].resample("ME").agg(["mean", "min", "max", "count"]).dropna(subset=["mean"])
    monthly.columns = ["mean", "min", "max", "count"]

    # Trend calculation (linear regression on daily means)
    trend_direction = None
    trend_slope = 0.0
    if len(daily) >= 2:
        x = np.arange(len(daily), dtype=float)
        y = daily["mean"].values
        slope, _ = np.polyfit(x, y, 1)
        trend_slope = float(slope)
        if abs(trend_slope) < 0.01:
            trend_direction = "stable"
        elif trend_slope > 0:
            trend_direction = "increasing"
        else:
            trend_direction = "decreasing"

    # Period-over-period change
    period_change_pct = None
    if len(daily) >= 2:
        half = len(daily) // 2
        first_half_mean = daily["mean"].iloc[:half].mean()
        second_half_mean = daily["mean"].iloc[half:].mean()
        if first_half_mean != 0:
            period_change_pct = float(((second_half_mean - first_half_mean) / first_half_mean) * 100)

    summary = {
        "current_value": float(daily["mean"].iloc[-1]) if len(daily) > 0 else None,
        "trend_direction": trend_direction,
        "trend_slope": trend_slope,
        "period_change_pct": period_change_pct,
        "min_value": float(daily["min"].min()) if len(daily) > 0 else None,
        "max_value": float(daily["max"].max()) if len(daily) > 0 else None,
    }

    return {
        "daily": daily.reset_index(),
        "weekly": weekly.reset_index(),
        "monthly": monthly.reset_index(),
        "summary": summary,
    }
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_trends.py -v`
Expected: All tests PASS

- [ ] **Step 5: Commit**

```bash
git add src/analysis/trends.py tests/test_trends.py
git commit -m "feat: add trend analyzer with rolling averages and slope detection"
```

---

## Task 7: Correlation Analyzer

**Files:**
- Create: `src/analysis/correlations.py`
- Create: `tests/test_correlations.py`

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_correlations.py
import numpy as np
import pandas as pd
import pytest

from src.analysis.correlations import analyze_correlations


@pytest.fixture
def correlated_metrics():
    """Two metrics with known positive correlation and one uncorrelated."""
    rng = np.random.default_rng(42)
    dates = pd.date_range("2025-01-01", periods=30, freq="D", tz="UTC")
    base = rng.normal(0, 1, 30)

    return {
        "metric_a": pd.DataFrame({
            "timestamp": dates,
            "value": base * 10 + 50,  # correlated with base
        }),
        "metric_b": pd.DataFrame({
            "timestamp": dates,
            "value": base * 5 + 100,  # positively correlated with a
        }),
        "metric_c": pd.DataFrame({
            "timestamp": dates,
            "value": rng.normal(70, 5, 30),  # uncorrelated noise
        }),
    }


class TestAnalyzeCorrelations:
    def test_returns_correlation_matrix(self, correlated_metrics):
        result = analyze_correlations(correlated_metrics)
        matrix = result["matrix"]
        assert matrix.shape == (3, 3)
        assert list(matrix.columns) == ["metric_a", "metric_b", "metric_c"]

    def test_detects_strong_positive_correlation(self, correlated_metrics):
        result = analyze_correlations(correlated_metrics)
        matrix = result["matrix"]
        # metric_a and metric_b should be strongly correlated
        assert matrix.loc["metric_a", "metric_b"] > 0.9

    def test_top_correlations_ranked(self, correlated_metrics):
        result = analyze_correlations(correlated_metrics)
        top = result["top_correlations"]
        assert len(top) > 0
        # First pair should be the strongest
        assert top[0]["metric_1"] in ("metric_a", "metric_b")
        assert top[0]["metric_2"] in ("metric_a", "metric_b")
        assert abs(top[0]["pearson"]) > 0.9

    def test_includes_spearman(self, correlated_metrics):
        result = analyze_correlations(correlated_metrics)
        top = result["top_correlations"]
        assert "spearman" in top[0]

    def test_lagged_correlations(self, correlated_metrics):
        result = analyze_correlations(correlated_metrics)
        assert "lagged" in result
        # Should have entries for lags 1-3
        assert len(result["lagged"]) > 0

    def test_single_metric(self):
        dates = pd.date_range("2025-01-01", periods=10, freq="D", tz="UTC")
        metrics = {
            "only_metric": pd.DataFrame({
                "timestamp": dates,
                "value": range(10),
            }),
        }
        result = analyze_correlations(metrics)
        assert result["matrix"].shape == (1, 1)
        assert result["top_correlations"] == []
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_correlations.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'src.analysis.correlations'`

- [ ] **Step 3: Implement the correlation analyzer**

```python
# src/analysis/correlations.py
from itertools import combinations
from typing import Any

import pandas as pd
from scipy import stats


def analyze_correlations(
    metrics: dict[str, pd.DataFrame],
    max_lag: int = 3,
) -> dict[str, Any]:
    """Compute pairwise correlations across multiple health metrics.

    Args:
        metrics: Dict mapping metric name to DataFrame with 'timestamp' and 'value' columns.
        max_lag: Maximum number of days for lagged correlation analysis.

    Returns:
        Dict with keys: matrix (DataFrame), top_correlations (list of dicts), lagged (list of dicts)
    """
    # Align all metrics by date (daily averages)
    daily_series = {}
    for name, df in metrics.items():
        df = df.copy()
        df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
        df["value"] = pd.to_numeric(df["value"], errors="coerce")
        daily = df.set_index("timestamp")["value"].resample("D").mean().dropna()
        daily_series[name] = daily

    aligned = pd.DataFrame(daily_series)

    # Correlation matrix (Pearson)
    matrix = aligned.corr(method="pearson")

    # Top correlations (all unique pairs, ranked by absolute strength)
    top_correlations = []
    metric_names = list(daily_series.keys())
    for m1, m2 in combinations(metric_names, 2):
        pair_data = aligned[[m1, m2]].dropna()
        if len(pair_data) < 3:
            continue
        pearson_r, pearson_p = stats.pearsonr(pair_data[m1], pair_data[m2])
        spearman_r, spearman_p = stats.spearmanr(pair_data[m1], pair_data[m2])
        top_correlations.append({
            "metric_1": m1,
            "metric_2": m2,
            "pearson": float(pearson_r),
            "pearson_p": float(pearson_p),
            "spearman": float(spearman_r),
            "spearman_p": float(spearman_p),
            "n_samples": len(pair_data),
        })

    top_correlations.sort(key=lambda x: abs(x["pearson"]), reverse=True)

    # Lagged correlations
    lagged = []
    for m1, m2 in combinations(metric_names, 2):
        for lag in range(1, max_lag + 1):
            s1 = daily_series[m1]
            s2 = daily_series[m2].shift(-lag)
            pair_data = pd.DataFrame({"a": s1, "b": s2}).dropna()
            if len(pair_data) < 3:
                continue
            r, p = stats.pearsonr(pair_data["a"], pair_data["b"])
            lagged.append({
                "metric_1": m1,
                "metric_2": m2,
                "lag_days": lag,
                "pearson": float(r),
                "pearson_p": float(p),
                "n_samples": len(pair_data),
            })

    lagged.sort(key=lambda x: abs(x["pearson"]), reverse=True)

    return {
        "matrix": matrix,
        "top_correlations": top_correlations,
        "lagged": lagged,
    }
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_correlations.py -v`
Expected: All tests PASS

- [ ] **Step 5: Commit**

```bash
git add src/analysis/correlations.py tests/test_correlations.py
git commit -m "feat: add correlation analyzer with Pearson, Spearman, and lagged analysis"
```

---

## Task 8: Anomaly Detector

**Files:**
- Create: `src/analysis/anomalies.py`
- Create: `tests/test_anomalies.py`

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_anomalies.py
import numpy as np
import pandas as pd
import pytest

from src.analysis.anomalies import detect_anomalies


@pytest.fixture
def metric_with_anomaly():
    """60 days of stable data with one injected anomaly on day 45."""
    rng = np.random.default_rng(42)
    dates = pd.date_range("2025-01-01", periods=60, freq="D", tz="UTC")
    values = rng.normal(70, 2, 60)  # mean=70, std=2
    values[44] = 85.0  # inject anomaly: ~7.5 SD above mean
    return pd.DataFrame({
        "timestamp": dates,
        "value": values,
        "unit": "count/min",
        "source_name": "Apple Watch",
        "device": None,
        "end_timestamp": dates,
    })


@pytest.fixture
def stable_metric():
    """60 days of very stable data with no anomalies."""
    dates = pd.date_range("2025-01-01", periods=60, freq="D", tz="UTC")
    values = [70.0] * 60  # perfectly stable
    return pd.DataFrame({
        "timestamp": dates,
        "value": values,
        "unit": "count/min",
        "source_name": "Apple Watch",
        "device": None,
        "end_timestamp": dates,
    })


class TestDetectAnomalies:
    def test_detects_injected_anomaly(self, metric_with_anomaly):
        result = detect_anomalies(metric_with_anomaly)
        anomalies = result["anomalies"]
        assert len(anomalies) >= 1
        # The injected anomaly should be detected
        anomaly_dates = anomalies["timestamp"].dt.date.tolist()
        assert pd.Timestamp("2025-02-14").date() in anomaly_dates

    def test_anomaly_has_expected_columns(self, metric_with_anomaly):
        result = detect_anomalies(metric_with_anomaly)
        anomalies = result["anomalies"]
        expected_cols = {"timestamp", "value", "expected_mean", "expected_std", "z_score", "severity"}
        assert expected_cols.issubset(set(anomalies.columns))

    def test_severity_levels(self, metric_with_anomaly):
        result = detect_anomalies(metric_with_anomaly)
        anomalies = result["anomalies"]
        valid_severities = {"info", "warning", "alert"}
        assert set(anomalies["severity"].unique()).issubset(valid_severities)
        # The big anomaly (7.5 SD) should be "alert"
        big_anomaly = anomalies[anomalies["value"] == 85.0]
        if len(big_anomaly) > 0:
            assert big_anomaly.iloc[0]["severity"] == "alert"

    def test_no_anomalies_in_stable_data(self, stable_metric):
        result = detect_anomalies(stable_metric)
        assert len(result["anomalies"]) == 0

    def test_summary(self, metric_with_anomaly):
        result = detect_anomalies(metric_with_anomaly)
        summary = result["summary"]
        assert "total_anomalies" in summary
        assert "by_severity" in summary
        assert summary["total_anomalies"] >= 1

    def test_empty_dataframe(self):
        empty_df = pd.DataFrame(columns=["timestamp", "value", "unit", "source_name", "device", "end_timestamp"])
        result = detect_anomalies(empty_df)
        assert len(result["anomalies"]) == 0
        assert result["summary"]["total_anomalies"] == 0
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_anomalies.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'src.analysis.anomalies'`

- [ ] **Step 3: Implement the anomaly detector**

```python
# src/analysis/anomalies.py
from typing import Any

import pandas as pd


def _assign_severity(z_score: float) -> str:
    """Assign severity based on absolute z-score."""
    abs_z = abs(z_score)
    if abs_z >= 3.0:
        return "alert"
    elif abs_z >= 2.5:
        return "warning"
    else:
        return "info"


def detect_anomalies(
    df: pd.DataFrame,
    window: int = 30,
    threshold: float = 2.0,
) -> dict[str, Any]:
    """Detect anomalous readings using rolling z-scores.

    Args:
        df: DataFrame with columns: timestamp, value, unit, source_name, device, end_timestamp
        window: Rolling window size in days for computing mean/std.
        threshold: Z-score threshold for flagging anomalies.

    Returns:
        Dict with keys: anomalies (DataFrame), summary (dict)
    """
    empty_result = {
        "anomalies": pd.DataFrame(columns=["timestamp", "value", "expected_mean", "expected_std", "z_score", "severity"]),
        "summary": {"total_anomalies": 0, "by_severity": {}},
    }

    if df.empty:
        return empty_result

    df = df.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna(subset=["value"]).sort_values("timestamp")

    if len(df) < window:
        return empty_result

    # Compute daily averages first to smooth intraday variation
    daily = df.set_index("timestamp")["value"].resample("D").mean().dropna()

    if len(daily) < window:
        return empty_result

    rolling_mean = daily.rolling(window=window, center=True, min_periods=window // 2).mean()
    rolling_std = daily.rolling(window=window, center=True, min_periods=window // 2).std()

    # Avoid division by zero
    rolling_std = rolling_std.replace(0, float("nan"))

    z_scores = (daily - rolling_mean) / rolling_std

    # Find anomalies
    anomaly_mask = z_scores.abs() >= threshold
    anomaly_indices = z_scores[anomaly_mask]

    if anomaly_indices.empty:
        return empty_result

    anomalies = pd.DataFrame({
        "timestamp": anomaly_indices.index,
        "value": daily[anomaly_mask].values,
        "expected_mean": rolling_mean[anomaly_mask].values,
        "expected_std": rolling_std[anomaly_mask].values,
        "z_score": anomaly_indices.values,
    })
    anomalies["severity"] = anomalies["z_score"].apply(_assign_severity)

    summary = {
        "total_anomalies": len(anomalies),
        "by_severity": anomalies["severity"].value_counts().to_dict(),
    }

    return {
        "anomalies": anomalies,
        "summary": summary,
    }
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_anomalies.py -v`
Expected: All tests PASS

- [ ] **Step 5: Commit**

```bash
git add src/analysis/anomalies.py tests/test_anomalies.py
git commit -m "feat: add anomaly detector with z-score and severity levels"
```

---

## Task 9: Report Generator

**Files:**
- Create: `src/reports/generator.py`
- Create: `src/reports/__main__.py`
- Create: `tests/test_generator.py`

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_generator.py
import os
import tempfile
from pathlib import Path

import pandas as pd
import pytest

from src.parser.xml_parser import parse_export
from src.reports.generator import generate_report

FIXTURE_PATH = Path(__file__).parent / "fixtures" / "sample_export.xml"


@pytest.fixture
def parsed_data_dir():
    """Parse the fixture XML and return the temp directory path."""
    with tempfile.TemporaryDirectory() as tmpdir:
        parse_export(str(FIXTURE_PATH), tmpdir)
        yield tmpdir


class TestGenerateReport:
    def test_creates_html_file(self, parsed_data_dir):
        with tempfile.TemporaryDirectory() as outdir:
            output_path = os.path.join(outdir, "report.html")
            generate_report(parsed_data_dir, output_path)
            assert os.path.exists(output_path)

    def test_html_contains_expected_sections(self, parsed_data_dir):
        with tempfile.TemporaryDirectory() as outdir:
            output_path = os.path.join(outdir, "report.html")
            generate_report(parsed_data_dir, output_path)
            with open(output_path) as f:
                html = f.read()
            assert "Executive Summary" in html
            assert "Trends" in html
            assert "Correlations" in html
            assert "Anomalies" in html

    def test_html_contains_plotly(self, parsed_data_dir):
        with tempfile.TemporaryDirectory() as outdir:
            output_path = os.path.join(outdir, "report.html")
            generate_report(parsed_data_dir, output_path)
            with open(output_path) as f:
                html = f.read()
            assert "plotly" in html.lower()

    def test_metric_filter(self, parsed_data_dir):
        with tempfile.TemporaryDirectory() as outdir:
            output_path = os.path.join(outdir, "report.html")
            generate_report(parsed_data_dir, output_path, metrics=["heart_rate"])
            with open(output_path) as f:
                html = f.read()
            assert "heart_rate" in html.lower() or "Heart Rate" in html
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_generator.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'src.reports.generator'`

- [ ] **Step 3: Implement the report generator**

```python
# src/reports/generator.py
import os
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from src.analysis.anomalies import detect_anomalies
from src.analysis.correlations import analyze_correlations
from src.analysis.trends import analyze_trends


def _load_metrics(data_dir: str, metrics: list[str] | None = None) -> dict[str, pd.DataFrame]:
    """Load Parquet files from data_dir. Optionally filter to specific metrics."""
    result = {}
    skip = {"workouts", "activity_summary"}
    for f in Path(data_dir).glob("*.parquet"):
        name = f.stem
        if name in skip:
            continue
        if metrics and name not in metrics:
            continue
        result[name] = pd.read_parquet(f)
    return result


def _metric_display_name(name: str) -> str:
    """Convert snake_case metric name to Title Case."""
    return name.replace("_", " ").title()


def _build_trend_chart(name: str, trend_result: dict) -> str:
    """Build a Plotly time-series chart for a metric and return HTML div."""
    daily = trend_result["daily"]
    if daily.empty:
        return ""

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=daily["timestamp"], y=daily["mean"],
        mode="lines", name="Daily Average",
        line=dict(color="#636EFA"),
    ))
    if "rolling_7d" in daily.columns:
        fig.add_trace(go.Scatter(
            x=daily["timestamp"], y=daily["rolling_7d"],
            mode="lines", name="7-Day Rolling Avg",
            line=dict(color="#EF553B", dash="dash"),
        ))
    if "rolling_30d" in daily.columns:
        fig.add_trace(go.Scatter(
            x=daily["timestamp"], y=daily["rolling_30d"],
            mode="lines", name="30-Day Rolling Avg",
            line=dict(color="#00CC96", dash="dot"),
        ))

    display_name = _metric_display_name(name)
    fig.update_layout(
        title=display_name,
        xaxis_title="Date",
        yaxis_title="Value",
        template="plotly_white",
        height=350,
        margin=dict(l=50, r=20, t=40, b=40),
    )
    return fig.to_html(full_html=False, include_plotlyjs=False)


def _build_correlation_heatmap(corr_result: dict) -> str:
    """Build a correlation heatmap and return HTML div."""
    matrix = corr_result["matrix"]
    if matrix.empty:
        return "<p>Not enough metrics for correlation analysis.</p>"

    labels = [_metric_display_name(c) for c in matrix.columns]
    fig = go.Figure(data=go.Heatmap(
        z=matrix.values,
        x=labels,
        y=labels,
        colorscale="RdBu_r",
        zmin=-1, zmax=1,
        text=matrix.round(2).values,
        texttemplate="%{text}",
    ))
    fig.update_layout(
        title="Metric Correlations (Pearson)",
        template="plotly_white",
        height=500,
        margin=dict(l=100, r=20, t=40, b=100),
    )
    return fig.to_html(full_html=False, include_plotlyjs=False)


def _build_anomaly_section(all_anomalies: list[dict]) -> str:
    """Build anomaly list as HTML."""
    if not all_anomalies:
        return "<p>No anomalies detected.</p>"

    severity_colors = {"alert": "#FF4444", "warning": "#FFAA00", "info": "#4488FF"}
    rows = []
    for a in sorted(all_anomalies, key=lambda x: x["timestamp"]):
        color = severity_colors.get(a["severity"], "#888")
        rows.append(
            f'<tr><td>{a["timestamp"].strftime("%Y-%m-%d")}</td>'
            f'<td>{_metric_display_name(a["metric"])}</td>'
            f'<td>{a["value"]:.1f}</td>'
            f'<td>{a["expected_mean"]:.1f} +/- {a["expected_std"]:.1f}</td>'
            f'<td style="color:{color};font-weight:bold">{a["severity"].upper()}</td></tr>'
        )
    return (
        '<table style="width:100%;border-collapse:collapse">'
        '<tr style="border-bottom:2px solid #ccc"><th>Date</th><th>Metric</th>'
        "<th>Value</th><th>Expected Range</th><th>Severity</th></tr>"
        + "\n".join(rows)
        + "</table>"
    )


def generate_report(
    data_dir: str,
    output_path: str,
    metrics: list[str] | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
) -> None:
    """Generate an HTML report with embedded Plotly charts.

    Args:
        data_dir: Directory containing parsed Parquet files.
        output_path: Path to write the HTML report.
        metrics: Optional list of metric names to include.
        start_date: Optional start date filter (YYYY-MM-DD).
        end_date: Optional end date filter (YYYY-MM-DD).
    """
    loaded = _load_metrics(data_dir, metrics)

    # Run analysis
    trend_results = {}
    all_anomalies = []
    for name, df in loaded.items():
        trend_results[name] = analyze_trends(df, start_date, end_date)
        anomaly_result = detect_anomalies(df)
        for _, row in anomaly_result["anomalies"].iterrows():
            all_anomalies.append({**row.to_dict(), "metric": name})

    corr_result = analyze_correlations(loaded)

    # Build executive summary
    summary_items = []
    for name, tr in trend_results.items():
        s = tr["summary"]
        if s["current_value"] is not None:
            direction = s["trend_direction"] or "stable"
            summary_items.append(
                f"<li><strong>{_metric_display_name(name)}</strong>: "
                f"Current avg {s['current_value']:.1f}, trend: {direction}</li>"
            )

    # Assemble HTML
    trend_charts = "\n".join(
        _build_trend_chart(name, tr) for name, tr in trend_results.items()
    )

    html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Apple Health Report</title>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; margin: 40px; color: #333; }}
        h1 {{ color: #1a1a2e; }}
        h2 {{ color: #16213e; border-bottom: 2px solid #e0e0e0; padding-bottom: 8px; margin-top: 40px; }}
        table {{ width: 100%; }}
        th, td {{ text-align: left; padding: 8px; border-bottom: 1px solid #eee; }}
    </style>
</head>
<body>
    <h1>Apple Health Report</h1>

    <h2>Executive Summary</h2>
    <ul>{"".join(summary_items)}</ul>
    <p>Total anomalies detected: {len(all_anomalies)}</p>

    <h2>Trends</h2>
    {trend_charts}

    <h2>Correlations</h2>
    {_build_correlation_heatmap(corr_result)}

    <h3>Top Correlations</h3>
    <ul>
    {"".join(
        f'<li>{_metric_display_name(c["metric_1"])} vs {_metric_display_name(c["metric_2"])}: '
        f'r={c["pearson"]:.3f} (p={c["pearson_p"]:.4f})</li>'
        for c in corr_result["top_correlations"][:10]
    )}
    </ul>

    <h2>Anomalies</h2>
    {_build_anomaly_section(all_anomalies)}
</body>
</html>"""

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w") as f:
        f.write(html)
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_generator.py -v`
Expected: All tests PASS

- [ ] **Step 5: Implement the reports CLI entry point**

```python
# src/reports/__main__.py
import argparse
import os
import re
import sys
import webbrowser
from datetime import datetime, timedelta

from src.reports.generator import generate_report

DEFAULT_DATA_DIR = "data"
DEFAULT_OUTPUT_DIR = "output"


def main():
    parser = argparse.ArgumentParser(description="Generate Apple Health analysis report")
    parser.add_argument("--start", help="Start date (YYYY-MM-DD)")
    parser.add_argument("--end", help="End date (YYYY-MM-DD)")
    parser.add_argument("--last", help="Recent period shorthand (e.g., 90d, 6m)")
    parser.add_argument("--metrics", help="Comma-separated metric names to include")
    parser.add_argument("--output", help="Output file path")
    parser.add_argument("--no-open", action="store_true", help="Don't open report in browser")
    args = parser.parse_args()

    if not os.path.exists(DEFAULT_DATA_DIR) or not os.listdir(DEFAULT_DATA_DIR):
        print("Error: No parsed data found. Run 'python -m src.parser' first.")
        sys.exit(1)

    # Handle --last shorthand
    start_date = args.start
    end_date = args.end
    if args.last:
        match = re.match(r"(\d+)([dm])", args.last)
        if match:
            n, unit = int(match.group(1)), match.group(2)
            if unit == "d":
                start_date = (datetime.now() - timedelta(days=n)).strftime("%Y-%m-%d")
            elif unit == "m":
                start_date = (datetime.now() - timedelta(days=n * 30)).strftime("%Y-%m-%d")

    metrics = args.metrics.split(",") if args.metrics else None

    today = datetime.now().strftime("%Y-%m-%d")
    output_path = args.output or os.path.join(DEFAULT_OUTPUT_DIR, f"report_{today}.html")

    print("Generating report...")
    generate_report(DEFAULT_DATA_DIR, output_path, metrics=metrics, start_date=start_date, end_date=end_date)
    print(f"Report saved to {output_path}")

    if not args.no_open:
        webbrowser.open(f"file://{os.path.abspath(output_path)}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 6: Commit**

```bash
git add src/reports/generator.py src/reports/__main__.py tests/test_generator.py
git commit -m "feat: add HTML report generator with Plotly charts and CLI entry point"
```

---

## Task 10: Streamlit Dashboard -- Overview Page

**Files:**
- Create: `src/dashboard/app.py`
- Create: `src/dashboard/pages/overview.py`

- [ ] **Step 1: Create the Streamlit app entry point**

```python
# src/dashboard/app.py
import streamlit as st

st.set_page_config(
    page_title="Apple Health Analyzer",
    page_icon="🫀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Navigation
pages = {
    "Overview": "src.dashboard.pages.overview",
    "Trends": "src.dashboard.pages.trends",
    "Correlations": "src.dashboard.pages.correlations",
    "Anomalies": "src.dashboard.pages.anomalies",
    "Data Explorer": "src.dashboard.pages.explorer",
}

st.sidebar.title("Apple Health Analyzer")
selection = st.sidebar.radio("Navigate", list(pages.keys()))

if selection == "Overview":
    from src.dashboard.pages.overview import render
    render()
elif selection == "Trends":
    from src.dashboard.pages.trends import render
    render()
elif selection == "Correlations":
    from src.dashboard.pages.correlations import render
    render()
elif selection == "Anomalies":
    from src.dashboard.pages.anomalies import render
    render()
elif selection == "Data Explorer":
    from src.dashboard.pages.explorer import render
    render()
```

- [ ] **Step 2: Create the Overview page**

```python
# src/dashboard/pages/overview.py
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.analysis.trends import analyze_trends

DATA_DIR = "data"


def _load_all_metrics() -> dict[str, pd.DataFrame]:
    """Load all metric Parquet files."""
    skip = {"workouts", "activity_summary"}
    metrics = {}
    data_path = Path(DATA_DIR)
    if not data_path.exists():
        return metrics
    for f in data_path.glob("*.parquet"):
        if f.stem not in skip:
            metrics[f.stem] = pd.read_parquet(f)
    return metrics


def _sparkline(values: list, color: str = "#636EFA") -> go.Figure:
    """Create a tiny sparkline chart."""
    fig = go.Figure(go.Scatter(
        y=values, mode="lines", line=dict(color=color, width=2),
    ))
    fig.update_layout(
        height=60, margin=dict(l=0, r=0, t=0, b=0),
        xaxis=dict(visible=False), yaxis=dict(visible=False),
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
    )
    return fig


def _display_name(name: str) -> str:
    return name.replace("_", " ").title()


def render():
    st.title("Health Overview")

    metrics = _load_all_metrics()
    if not metrics:
        st.warning("No parsed data found. Run `python -m src.parser` first.")
        return

    # Key metrics to highlight at the top
    highlight_order = [
        "resting_heart_rate", "heart_rate_variability_sdnn", "vo2_max",
        "respiratory_rate", "oxygen_saturation", "step_count",
        "active_energy_burned", "sleep_analysis",
    ]
    highlight = [m for m in highlight_order if m in metrics]
    remaining = [m for m in metrics if m not in highlight]
    ordered = highlight + remaining

    # Display as a grid of stat cards
    cols = st.columns(min(len(ordered), 4))
    for i, name in enumerate(ordered):
        col = cols[i % len(cols)]
        df = metrics[name]
        trend = analyze_trends(df)
        summary = trend["summary"]

        with col:
            st.subheader(_display_name(name))
            if summary["current_value"] is not None:
                direction_icon = {"increasing": "↑", "decreasing": "↓", "stable": "→"}.get(
                    summary["trend_direction"] or "stable", "→"
                )
                st.metric(
                    label="Current Avg",
                    value=f"{summary['current_value']:.1f}",
                    delta=f"{summary['period_change_pct']:.1f}% {direction_icon}" if summary["period_change_pct"] else None,
                )
                daily = trend["daily"]
                if not daily.empty and len(daily) >= 2:
                    st.plotly_chart(
                        _sparkline(daily["mean"].tail(30).tolist()),
                        use_container_width=True,
                        key=f"spark_{name}",
                    )
            else:
                st.write("No numeric data")

    # Activity summary section
    activity_path = Path(DATA_DIR) / "activity_summary.parquet"
    if activity_path.exists():
        st.subheader("Activity Rings (Recent)")
        activity = pd.read_parquet(activity_path).tail(7)
        st.dataframe(activity, use_container_width=True)

    # Workouts section
    workouts_path = Path(DATA_DIR) / "workouts.parquet"
    if workouts_path.exists():
        st.subheader("Recent Workouts")
        workouts = pd.read_parquet(workouts_path).tail(10)
        st.dataframe(workouts, use_container_width=True)
```

- [ ] **Step 3: Smoke test the dashboard**

Run: `streamlit run src/dashboard/app.py` (manual -- verify the Overview page loads)

- [ ] **Step 4: Commit**

```bash
git add src/dashboard/app.py src/dashboard/pages/overview.py
git commit -m "feat: add Streamlit dashboard with overview page"
```

---

## Task 11: Streamlit Dashboard -- Trends Page

**Files:**
- Create: `src/dashboard/pages/trends.py`

- [ ] **Step 1: Implement the Trends page**

```python
# src/dashboard/pages/trends.py
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.analysis.trends import analyze_trends

DATA_DIR = "data"


def _load_metric_names() -> list[str]:
    skip = {"workouts", "activity_summary"}
    data_path = Path(DATA_DIR)
    if not data_path.exists():
        return []
    return sorted(f.stem for f in data_path.glob("*.parquet") if f.stem not in skip)


def _display_name(name: str) -> str:
    return name.replace("_", " ").title()


def render():
    st.title("Trend Explorer")

    metric_names = _load_metric_names()
    if not metric_names:
        st.warning("No parsed data found. Run `python -m src.parser` first.")
        return

    # Sidebar controls
    selected = st.selectbox("Select Metric", metric_names, format_func=_display_name)
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", value=None)
    with col2:
        end_date = st.date_input("End Date", value=None)

    # Load and analyze
    df = pd.read_parquet(Path(DATA_DIR) / f"{selected}.parquet")
    start_str = start_date.isoformat() if start_date else None
    end_str = end_date.isoformat() if end_date else None
    result = analyze_trends(df, start_date=start_str, end_date=end_str)

    # Summary stats
    summary = result["summary"]
    if summary["current_value"] is not None:
        cols = st.columns(4)
        cols[0].metric("Current Avg", f"{summary['current_value']:.1f}")
        cols[1].metric("Trend", summary["trend_direction"] or "N/A")
        cols[2].metric("Min", f"{summary['min_value']:.1f}" if summary["min_value"] else "N/A")
        cols[3].metric("Max", f"{summary['max_value']:.1f}" if summary["max_value"] else "N/A")

    # Main trend chart
    daily = result["daily"]
    if not daily.empty:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=daily["timestamp"], y=daily["mean"],
            mode="lines", name="Daily Average",
            line=dict(color="#636EFA"),
        ))
        if "rolling_7d" in daily.columns:
            fig.add_trace(go.Scatter(
                x=daily["timestamp"], y=daily["rolling_7d"],
                mode="lines", name="7-Day Rolling Avg",
                line=dict(color="#EF553B", dash="dash"),
            ))
        if "rolling_30d" in daily.columns:
            fig.add_trace(go.Scatter(
                x=daily["timestamp"], y=daily["rolling_30d"],
                mode="lines", name="30-Day Rolling Avg",
                line=dict(color="#00CC96", dash="dot"),
            ))
        fig.update_layout(
            title=_display_name(selected),
            xaxis_title="Date", yaxis_title="Value",
            template="plotly_white", height=500,
        )
        st.plotly_chart(fig, use_container_width=True)

    # Weekly and monthly views
    tab_weekly, tab_monthly = st.tabs(["Weekly", "Monthly"])
    with tab_weekly:
        weekly = result["weekly"]
        if not weekly.empty:
            st.dataframe(weekly, use_container_width=True)
    with tab_monthly:
        monthly = result["monthly"]
        if not monthly.empty:
            st.dataframe(monthly, use_container_width=True)
```

- [ ] **Step 2: Commit**

```bash
git add src/dashboard/pages/trends.py
git commit -m "feat: add trends page to Streamlit dashboard"
```

---

## Task 12: Streamlit Dashboard -- Correlations Page

**Files:**
- Create: `src/dashboard/pages/correlations.py`

- [ ] **Step 1: Implement the Correlations page**

```python
# src/dashboard/pages/correlations.py
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.analysis.correlations import analyze_correlations

DATA_DIR = "data"


def _load_all_metrics() -> dict[str, pd.DataFrame]:
    skip = {"workouts", "activity_summary"}
    metrics = {}
    data_path = Path(DATA_DIR)
    if not data_path.exists():
        return metrics
    for f in data_path.glob("*.parquet"):
        if f.stem not in skip:
            df = pd.read_parquet(f)
            # Only include metrics with numeric values
            df["value"] = pd.to_numeric(df.get("value"), errors="coerce")
            if df["value"].notna().any():
                metrics[f.stem] = df
    return metrics


def _display_name(name: str) -> str:
    return name.replace("_", " ").title()


def render():
    st.title("Correlation Analysis")

    metrics = _load_all_metrics()
    if len(metrics) < 2:
        st.warning("Need at least 2 numeric metrics for correlation analysis.")
        return

    # Method selection
    method = st.radio("Correlation Method", ["Pearson", "Spearman"], horizontal=True)

    result = analyze_correlations(metrics)
    matrix = result["matrix"]

    # Heatmap
    labels = [_display_name(c) for c in matrix.columns]
    fig = go.Figure(data=go.Heatmap(
        z=matrix.values,
        x=labels, y=labels,
        colorscale="RdBu_r",
        zmin=-1, zmax=1,
        text=matrix.round(2).values,
        texttemplate="%{text}",
    ))
    fig.update_layout(
        title=f"Correlation Matrix ({method})",
        template="plotly_white",
        height=600,
        margin=dict(l=120, r=20, t=40, b=120),
    )
    st.plotly_chart(fig, use_container_width=True)

    # Top correlations table
    st.subheader("Strongest Correlations")
    top = result["top_correlations"][:15]
    if top:
        display_data = []
        for c in top:
            display_data.append({
                "Metric 1": _display_name(c["metric_1"]),
                "Metric 2": _display_name(c["metric_2"]),
                "Pearson r": f"{c['pearson']:.3f}",
                "Spearman r": f"{c['spearman']:.3f}",
                "Samples": c["n_samples"],
            })
        st.dataframe(pd.DataFrame(display_data), use_container_width=True)

    # Scatter plot for selected pair
    st.subheader("Explore Pair")
    metric_names = list(metrics.keys())
    col1, col2 = st.columns(2)
    with col1:
        m1 = st.selectbox("Metric 1", metric_names, format_func=_display_name, key="corr_m1")
    with col2:
        m2 = st.selectbox("Metric 2", [m for m in metric_names if m != m1], format_func=_display_name, key="corr_m2")

    # Align by day
    df1 = metrics[m1].copy()
    df1["timestamp"] = pd.to_datetime(df1["timestamp"], utc=True)
    s1 = df1.set_index("timestamp")["value"].resample("D").mean().dropna()

    df2 = metrics[m2].copy()
    df2["timestamp"] = pd.to_datetime(df2["timestamp"], utc=True)
    s2 = df2.set_index("timestamp")["value"].resample("D").mean().dropna()

    aligned = pd.DataFrame({m1: s1, m2: s2}).dropna()
    if len(aligned) >= 2:
        fig = px.scatter(
            aligned, x=m1, y=m2,
            labels={m1: _display_name(m1), m2: _display_name(m2)},
            trendline="ols",
            template="plotly_white",
        )
        fig.update_layout(height=450)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Not enough overlapping data to plot.")

    # Lagged correlations
    st.subheader("Lagged Correlations")
    lagged = result["lagged"][:10]
    if lagged:
        lag_data = []
        for l in lagged:
            lag_data.append({
                "Metric 1": _display_name(l["metric_1"]),
                "Metric 2": _display_name(l["metric_2"]),
                "Lag (days)": l["lag_days"],
                "Pearson r": f"{l['pearson']:.3f}",
                "Samples": l["n_samples"],
            })
        st.dataframe(pd.DataFrame(lag_data), use_container_width=True)
```

- [ ] **Step 2: Commit**

```bash
git add src/dashboard/pages/correlations.py
git commit -m "feat: add correlations page with heatmap, scatter plots, and lagged analysis"
```

---

## Task 13: Streamlit Dashboard -- Anomalies Page

**Files:**
- Create: `src/dashboard/pages/anomalies.py`

- [ ] **Step 1: Implement the Anomalies page**

```python
# src/dashboard/pages/anomalies.py
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.analysis.anomalies import detect_anomalies

DATA_DIR = "data"


def _display_name(name: str) -> str:
    return name.replace("_", " ").title()


def render():
    st.title("Anomaly Detection")

    data_path = Path(DATA_DIR)
    if not data_path.exists():
        st.warning("No parsed data found. Run `python -m src.parser` first.")
        return

    skip = {"workouts", "activity_summary"}
    all_anomalies = []
    metric_names = []

    for f in sorted(data_path.glob("*.parquet")):
        if f.stem in skip:
            continue
        metric_names.append(f.stem)
        df = pd.read_parquet(f)
        result = detect_anomalies(df)
        for _, row in result["anomalies"].iterrows():
            all_anomalies.append({**row.to_dict(), "metric": f.stem})

    if not all_anomalies:
        st.success("No anomalies detected across all metrics.")
        return

    anomalies_df = pd.DataFrame(all_anomalies)

    # Filters
    col1, col2 = st.columns(2)
    with col1:
        severity_filter = st.multiselect(
            "Severity", ["info", "warning", "alert"],
            default=["info", "warning", "alert"],
        )
    with col2:
        metric_filter = st.multiselect(
            "Metrics", metric_names,
            default=metric_names,
            format_func=_display_name,
        )

    filtered = anomalies_df[
        (anomalies_df["severity"].isin(severity_filter))
        & (anomalies_df["metric"].isin(metric_filter))
    ]

    # Summary stats
    cols = st.columns(3)
    cols[0].metric("Total Anomalies", len(filtered))
    cols[1].metric("Alerts", len(filtered[filtered["severity"] == "alert"]))
    cols[2].metric("Warnings", len(filtered[filtered["severity"] == "warning"]))

    # Timeline chart
    if not filtered.empty:
        severity_colors = {"alert": "#FF4444", "warning": "#FFAA00", "info": "#4488FF"}
        fig = go.Figure()
        for severity in ["alert", "warning", "info"]:
            subset = filtered[filtered["severity"] == severity]
            if subset.empty:
                continue
            fig.add_trace(go.Scatter(
                x=subset["timestamp"],
                y=subset["z_score"].abs(),
                mode="markers",
                name=severity.capitalize(),
                marker=dict(color=severity_colors[severity], size=10),
                text=[f"{_display_name(m)}: {v:.1f}" for m, v in zip(subset["metric"], subset["value"])],
                hoverinfo="text+x",
            ))
        fig.update_layout(
            title="Anomaly Timeline",
            xaxis_title="Date",
            yaxis_title="Absolute Z-Score",
            template="plotly_white",
            height=400,
        )
        st.plotly_chart(fig, use_container_width=True)

    # Detailed table
    st.subheader("Anomaly Details")
    display = filtered.copy()
    display["metric"] = display["metric"].apply(_display_name)
    display["timestamp"] = pd.to_datetime(display["timestamp"]).dt.strftime("%Y-%m-%d")
    for col in ["value", "expected_mean", "expected_std", "z_score"]:
        if col in display.columns:
            display[col] = display[col].round(2)
    st.dataframe(
        display[["timestamp", "metric", "value", "expected_mean", "expected_std", "z_score", "severity"]],
        use_container_width=True,
    )
```

- [ ] **Step 2: Commit**

```bash
git add src/dashboard/pages/anomalies.py
git commit -m "feat: add anomalies page with timeline and severity filtering"
```

---

## Task 14: Streamlit Dashboard -- Data Explorer Page

**Files:**
- Create: `src/dashboard/pages/explorer.py`

- [ ] **Step 1: Implement the Data Explorer page**

```python
# src/dashboard/pages/explorer.py
from pathlib import Path

import pandas as pd
import streamlit as st

DATA_DIR = "data"


def _display_name(name: str) -> str:
    return name.replace("_", " ").title()


def render():
    st.title("Data Explorer")

    data_path = Path(DATA_DIR)
    if not data_path.exists():
        st.warning("No parsed data found. Run `python -m src.parser` first.")
        return

    # List all available data files
    files = sorted(f.stem for f in data_path.glob("*.parquet"))
    if not files:
        st.warning("No data files found.")
        return

    selected = st.selectbox("Select Dataset", files, format_func=_display_name)
    df = pd.read_parquet(data_path / f"{selected}.parquet")

    # Date filter
    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        col1, col2 = st.columns(2)
        min_date = df["timestamp"].min().date()
        max_date = df["timestamp"].max().date()
        with col1:
            start = st.date_input("From", value=min_date, min_value=min_date, max_value=max_date, key="exp_start")
        with col2:
            end = st.date_input("To", value=max_date, min_value=min_date, max_value=max_date, key="exp_end")
        mask = (df["timestamp"].dt.date >= start) & (df["timestamp"].dt.date <= end)
        df = df[mask]
    elif "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"])
        col1, col2 = st.columns(2)
        min_date = df["date"].min().date()
        max_date = df["date"].max().date()
        with col1:
            start = st.date_input("From", value=min_date, min_value=min_date, max_value=max_date, key="exp_start")
        with col2:
            end = st.date_input("To", value=max_date, min_value=min_date, max_value=max_date, key="exp_end")
        mask = (df["date"].dt.date >= start) & (df["date"].dt.date <= end)
        df = df[mask]

    # Source filter (if available)
    if "source_name" in df.columns:
        sources = df["source_name"].dropna().unique().tolist()
        if len(sources) > 1:
            selected_sources = st.multiselect("Source", sources, default=sources)
            df = df[df["source_name"].isin(selected_sources)]

    # Display stats
    st.write(f"**{len(df):,} records**")
    if "value" in df.columns:
        numeric_values = pd.to_numeric(df["value"], errors="coerce").dropna()
        if len(numeric_values) > 0:
            cols = st.columns(4)
            cols[0].metric("Mean", f"{numeric_values.mean():.2f}")
            cols[1].metric("Median", f"{numeric_values.median():.2f}")
            cols[2].metric("Min", f"{numeric_values.min():.2f}")
            cols[3].metric("Max", f"{numeric_values.max():.2f}")

    # Data table
    st.dataframe(df, use_container_width=True)

    # CSV export
    csv = df.to_csv(index=False)
    st.download_button(
        label="Download as CSV",
        data=csv,
        file_name=f"{selected}.csv",
        mime="text/csv",
    )
```

- [ ] **Step 2: Commit**

```bash
git add src/dashboard/pages/explorer.py
git commit -m "feat: add data explorer page with filtering and CSV export"
```

---

## Task 15: Integration Test & Final Verification

**Files:**
- Verify: all existing files work together end-to-end

- [ ] **Step 1: Run all unit tests**

Run: `pytest tests/ -v`
Expected: All tests PASS

- [ ] **Step 2: Run end-to-end smoke test**

```bash
# Parse fixture
python -m src.parser tests/fixtures/sample_export.xml

# Generate report
python -m src.reports --no-open

# Verify output exists
ls output/
```

Expected: Parquet files in `data/`, HTML report in `output/`

- [ ] **Step 3: Verify .gitignore works**

Run: `git status`
Expected: No files from `data/`, `exports/`, or `output/` appear as untracked

- [ ] **Step 4: Final commit**

```bash
git add -A
git commit -m "chore: verify end-to-end integration"
```
