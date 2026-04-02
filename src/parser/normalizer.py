import re
from datetime import datetime

def _camel_to_snake(name: str) -> str:
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
    s = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", s)
    return s.lower()

def normalize_type_identifier(identifier: str) -> str:
    prefixes = ["HKQuantityTypeIdentifier", "HKCategoryTypeIdentifier", "HKWorkoutActivityType", "HKDataType"]
    for prefix in prefixes:
        if identifier.startswith(prefix):
            identifier = identifier[len(prefix):]
            break
    return _camel_to_snake(identifier)

def _parse_datetime(date_str: str) -> datetime:
    return datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S %z")

def normalize_record(attribs: dict) -> dict:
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
    return {
        "date": attribs["dateComponents"],
        "active_energy_burned": float(attribs.get("activeEnergyBurned", 0)),
        "exercise_minutes": float(attribs.get("appleExerciseTime", 0)),
        "stand_hours": int(attribs.get("appleStandHours", 0)),
    }
