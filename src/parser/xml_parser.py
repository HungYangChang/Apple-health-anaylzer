import os
from collections import defaultdict
import pandas as pd
from lxml import etree
from src.parser.normalizer import normalize_activity_summary, normalize_record, normalize_type_identifier, normalize_workout

def parse_export(xml_path: str, output_dir: str) -> dict[str, int]:
    os.makedirs(output_dir, exist_ok=True)
    records_by_type = defaultdict(list)
    workouts = []
    activity_summaries = []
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
        elem.clear()
        while elem.getprevious() is not None:
            del elem.getparent()[0]
    counts = {}
    for metric_type, records in records_by_type.items():
        df = pd.DataFrame(records)
        df.to_parquet(os.path.join(output_dir, f"{metric_type}.parquet"), index=False)
        counts[metric_type] = len(records)
    if workouts:
        pd.DataFrame(workouts).to_parquet(os.path.join(output_dir, "workouts.parquet"), index=False)
        counts["workouts"] = len(workouts)
    if activity_summaries:
        pd.DataFrame(activity_summaries).to_parquet(os.path.join(output_dir, "activity_summary.parquet"), index=False)
        counts["activity_summary"] = len(activity_summaries)
    return counts
