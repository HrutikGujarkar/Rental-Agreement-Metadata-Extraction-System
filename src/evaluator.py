"""Exact-match evaluation with per-field and micro-averaged recall....BY HRUTIK"""

from pathlib import Path
import pandas as pd

FIELDS = {
    "agreement_value": "Aggrement Value",
    "agreement_start_date": "Aggrement Start Date",
    "agreement_end_date": "Aggrement End Date",
    "renewal_notice_days": "Renewal Notice (Days)",
    "party_one": "Party One",
    "party_two": "Party Two",
}


def _read_csv(path: str | Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def evaluate_predictions(ground_truth_csv: str | Path, predictions_csv: str | Path) -> tuple[pd.DataFrame, dict]:
    """Compare frozen predictions to labeled rows; blank labels are excluded."""
    truth = _read_csv(ground_truth_csv)
    predictions = _read_csv(predictions_csv)
    if "File Name" not in truth or "File Name" not in predictions:
        raise ValueError("Both CSVs must include a 'File Name' column.")
    required = ["File Name", *FIELDS.values()]
    missing_columns = [name for name in required if name not in truth]
    if missing_columns:
        raise ValueError(f"Ground truth is missing columns: {', '.join(missing_columns)}")
    duplicate_truth_ids = truth["File Name"][truth["File Name"].duplicated()].tolist()
    if duplicate_truth_ids:
        raise ValueError(f"Ground truth contains duplicate document IDs: {duplicate_truth_ids}")
    duplicate_ids = predictions["File Name"][predictions["File Name"].duplicated()].tolist()
    if duplicate_ids:
        raise ValueError(f"Predictions contain duplicate document IDs: {duplicate_ids}")
    indexed = predictions.set_index("File Name", drop=False)
    rows = []
    totals = {"correct": 0, "incorrect": 0, "missing": 0, "labeled": 0}
    field_stats = {}
    for _, actual in truth.iterrows():
        key = actual["File Name"]
        found = indexed.loc[key] if key in indexed.index else None
        result = {"File Name": key}
        for field, label_col in FIELDS.items():
            expected = str(actual[label_col]).strip()
            got = str(found.get(field, "")).strip() if found is not None else ""
            result[field + "_ground_truth"] = expected
            result[field + "_prediction"] = got
            if not expected:
                result[field + "_status"] = "unlabeled"
                continue
            totals["labeled"] += 1
            stats = field_stats.setdefault(field, {"correct": 0, "incorrect": 0, "missing": 0, "labeled": 0})
            stats["labeled"] += 1
            if not got:
                result[field + "_status"] = "missing"
                stats["missing"] += 1
                totals["missing"] += 1
            elif got == expected:
                result[field + "_status"] = "correct"
                stats["correct"] += 1
                totals["correct"] += 1
            else:
                result[field + "_status"] = "incorrect"
                stats["incorrect"] += 1
                totals["incorrect"] += 1
        rows.append(result)
    metrics = {}
    for field, stats in field_stats.items():
        metrics[field] = {**stats, "recall": stats["correct"] / stats["labeled"] if stats["labeled"] else None}
    metrics["overall_micro"] = {
        **totals,
        "recall": totals["correct"] / totals["labeled"] if totals["labeled"] else None,
    }
    return pd.DataFrame(rows), metrics
