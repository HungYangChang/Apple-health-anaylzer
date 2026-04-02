import os
import tempfile

import pandas as pd

from src.parser.xml_parser import parse_export

FIXTURE_PATH = os.path.join(os.path.dirname(__file__), "fixtures", "sample_export.xml")

EXPECTED_METRIC_FILES = [
    "heart_rate",
    "step_count",
    "vo2_max",
    "respiratory_rate",
    "oxygen_saturation",
    "heart_rate_variability_sdnn",
    "sleep_analysis",
    "resting_heart_rate",
    "active_energy_burned",
]


def _parse_to_tmpdir():
    tmpdir = tempfile.mkdtemp()
    counts = parse_export(FIXTURE_PATH, tmpdir)
    return tmpdir, counts


def test_heart_rate_parquet_has_10_records():
    tmpdir, counts = _parse_to_tmpdir()
    path = os.path.join(tmpdir, "heart_rate.parquet")
    assert os.path.exists(path)
    df = pd.read_parquet(path)
    assert len(df) == 10


def test_all_9_metric_parquets_exist():
    tmpdir, counts = _parse_to_tmpdir()
    for metric in EXPECTED_METRIC_FILES:
        path = os.path.join(tmpdir, f"{metric}.parquet")
        assert os.path.exists(path), f"Missing parquet file: {metric}.parquet"


def test_workouts_parquet():
    tmpdir, counts = _parse_to_tmpdir()
    path = os.path.join(tmpdir, "workouts.parquet")
    assert os.path.exists(path)
    df = pd.read_parquet(path)
    assert len(df) == 2
    types = sorted(df["workout_type"].tolist())
    assert types == ["cycling", "running"]


def test_activity_summary_parquet():
    tmpdir, counts = _parse_to_tmpdir()
    path = os.path.join(tmpdir, "activity_summary.parquet")
    assert os.path.exists(path)
    df = pd.read_parquet(path)
    assert len(df) == 5


def test_step_count_values():
    tmpdir, counts = _parse_to_tmpdir()
    df = pd.read_parquet(os.path.join(tmpdir, "step_count.parquet"))
    assert df["value"].tolist() == [8523.0, 12045.0, 6789.0, 15234.0, 9876.0]


def test_sleep_analysis_string_values():
    tmpdir, counts = _parse_to_tmpdir()
    df = pd.read_parquet(os.path.join(tmpdir, "sleep_analysis.parquet"))
    # Values should be strings (object or pandas StringDtype, depending on version)
    assert pd.api.types.is_string_dtype(df["value"])
