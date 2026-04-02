from datetime import datetime, timezone, timedelta

from src.parser.normalizer import (
    normalize_type_identifier,
    normalize_record,
    normalize_workout,
    normalize_activity_summary,
)

# ── normalize_type_identifier ──────────────────────────────────────────

def test_quantity_type():
    assert normalize_type_identifier("HKQuantityTypeIdentifierHeartRate") == "heart_rate"

def test_category_type():
    assert normalize_type_identifier("HKCategoryTypeIdentifierSleepAnalysis") == "sleep_analysis"

def test_vo2max():
    assert normalize_type_identifier("HKQuantityTypeIdentifierVO2Max") == "vo2_max"

def test_hrv():
    assert normalize_type_identifier("HKQuantityTypeIdentifierHeartRateVariabilitySDNN") == "heart_rate_variability_sdnn"

def test_workout_type():
    assert normalize_type_identifier("HKWorkoutActivityTypeRunning") == "running"

def test_unknown_prefix():
    assert normalize_type_identifier("SomeUnknownType") == "some_unknown_type"


# ── normalize_record ───────────────────────────────────────────────────

PST = timezone(timedelta(hours=-8))

QUANTITY_ATTRIBS = {
    "type": "HKQuantityTypeIdentifierHeartRate",
    "sourceName": "Apple Watch",
    "unit": "count/min",
    "startDate": "2025-01-10 08:15:00 -0800",
    "endDate": "2025-01-10 08:15:00 -0800",
    "value": "72",
    "device": "<<HKDevice ...>>",
}

CATEGORY_ATTRIBS = {
    "type": "HKCategoryTypeIdentifierSleepAnalysis",
    "sourceName": "Apple Watch",
    "startDate": "2025-01-10 00:30:00 -0800",
    "endDate": "2025-01-10 03:30:00 -0800",
    "value": "HKCategoryValueSleepAnalysisAsleepCore",
}


def test_normalize_record_quantity():
    rec = normalize_record(QUANTITY_ATTRIBS)
    assert rec["metric_type"] == "heart_rate"
    assert isinstance(rec["value"], float)
    assert rec["value"] == 72.0
    assert rec["timestamp"] == datetime(2025, 1, 10, 8, 15, 0, tzinfo=PST)
    assert rec["end_timestamp"] == datetime(2025, 1, 10, 8, 15, 0, tzinfo=PST)
    assert rec["unit"] == "count/min"
    assert rec["source_name"] == "Apple Watch"
    assert rec["device"] == "<<HKDevice ...>>"


def test_normalize_record_category():
    rec = normalize_record(CATEGORY_ATTRIBS)
    assert rec["metric_type"] == "sleep_analysis"
    assert rec["value"] == "HKCategoryValueSleepAnalysisAsleepCore"  # string, not float
    assert rec["unit"] is None  # unit is None for category types


def test_normalize_record_missing_device():
    attribs = {**QUANTITY_ATTRIBS}
    del attribs["device"]
    rec = normalize_record(attribs)
    assert rec["device"] is None


# ── normalize_workout ──────────────────────────────────────────────────

RUNNING_WORKOUT = {
    "workoutActivityType": "HKWorkoutActivityTypeRunning",
    "startDate": "2025-01-11 07:00:00 -0800",
    "endDate": "2025-01-11 07:32:30 -0800",
    "duration": "32.5",
    "totalEnergyBurned": "345",
    "totalDistance": "5.12",
    "sourceName": "Apple Watch",
}

YOGA_WORKOUT = {
    "workoutActivityType": "HKWorkoutActivityTypeYoga",
    "startDate": "2025-01-12 09:00:00 -0800",
    "endDate": "2025-01-12 10:00:00 -0800",
    "duration": "60.0",
    "totalEnergyBurned": "180",
    "sourceName": "Apple Watch",
}


def test_normalize_workout_running():
    w = normalize_workout(RUNNING_WORKOUT)
    assert w["workout_type"] == "running"
    assert w["duration_minutes"] == 32.5
    assert w["energy_burned_kcal"] == 345.0
    assert w["distance_km"] == 5.12
    assert w["source_name"] == "Apple Watch"
    assert w["start_time"] == datetime(2025, 1, 11, 7, 0, 0, tzinfo=PST)
    assert w["end_time"] == datetime(2025, 1, 11, 7, 32, 30, tzinfo=PST)


def test_normalize_workout_yoga_no_distance():
    w = normalize_workout(YOGA_WORKOUT)
    assert w["workout_type"] == "yoga"
    assert w["distance_km"] is None
    assert w["energy_burned_kcal"] == 180.0


# ── normalize_activity_summary ─────────────────────────────────────────

ACTIVITY_ATTRIBS = {
    "dateComponents": "2025-01-10",
    "activeEnergyBurned": "485",
    "appleExerciseTime": "28",
    "appleStandHours": "10",
}


def test_normalize_activity_summary():
    s = normalize_activity_summary(ACTIVITY_ATTRIBS)
    assert s["date"] == "2025-01-10"
    assert s["active_energy_burned"] == 485.0
    assert s["exercise_minutes"] == 28.0
    assert s["stand_hours"] == 10
