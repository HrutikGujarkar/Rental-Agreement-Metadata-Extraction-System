"""Run zero-shot validation against mapped training documents only.....BY HRUTIK."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from src.evaluator import evaluate_predictions
from src.pipeline import DocumentPipeline
from scripts.run_predictions import document_id

FIELDS = [
    "agreement_value",
    "agreement_start_date",
    "agreement_end_date",
    "renewal_notice_days",
    "party_one",
    "party_two",
]
AGREEMENT_GROUPS = {
    "6683127-House-Rental-Contract-GERALDINE-GALINATO-v2-Page-1": "geraldine_galinato",
    "6683129-House-Rental-Contract-Geraldine-Galinato-v2": "geraldine_galinato",
}


def _read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def _write_csv(path: Path, rows: list[dict[str, str]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def run_validation(
    train_dir: Path,
    train_csv: Path,
    predictions_path: Path,
    report_dir: Path,
) -> dict:
    """Predict mapped training documents without passing labels to the model."""
    files = {
        document_id(path): path
        for path in train_dir.iterdir()
        if path.is_file() and path.suffix.lower() in {".docx", ".png"}
    }
    overlap = set(files) & {
        document_id(path)
        for path in (train_dir.parent / "test").iterdir()
        if path.is_file() and path.suffix.lower() in {".docx", ".png"}
    }
    prediction_ids = sorted(set(files) - overlap)
    if not prediction_ids:
        raise ValueError("No training documents are available for prediction.")

    prediction_rows = []
    pipeline = DocumentPipeline()
    for doc_id in prediction_ids:
        path = files[doc_id]
        outcome = pipeline.extract(path.name, path.read_bytes())
        if outcome.warnings:
            raise RuntimeError(f"Extraction warning for {path.name}: {'; '.join(outcome.warnings)}")
        prediction_rows.append({"File Name": doc_id, **outcome.metadata.model_dump()})

    predictions_path.parent.mkdir(parents=True, exist_ok=True)
    _write_csv(predictions_path, prediction_rows, ["File Name", *FIELDS])
    frozen_hash = hashlib.sha256(predictions_path.read_bytes()).hexdigest()

    labels = {row["File Name"]: row for row in _read_rows(train_csv)}
    eligible_ids = sorted(set(prediction_ids) & set(labels))
    if not eligible_ids:
        raise ValueError("No predicted training documents have matching labels.")
    selected_truth = [labels[doc_id] for doc_id in eligible_ids]
    prediction_by_id = {row["File Name"]: row for row in prediction_rows}
    with TemporaryDirectory() as temporary_directory:
        temporary_path = Path(temporary_directory)
        truth_path = temporary_path / "ground_truth.csv"
        scored_predictions = temporary_path / "scored_predictions.csv"
        _write_csv(truth_path, selected_truth, list(selected_truth[0]))
        _write_csv(
            scored_predictions,
            [prediction_by_id[doc_id] for doc_id in eligible_ids],
            ["File Name", *FIELDS],
        )
        details, metrics = evaluate_predictions(truth_path, scored_predictions)
    if hashlib.sha256(predictions_path.read_bytes()).hexdigest() != frozen_hash:
        raise RuntimeError("Predictions changed while validation metrics were calculated.")

    roster = [
        {
            "File Name": doc_id,
            "Agreement Group": AGREEMENT_GROUPS.get(doc_id, doc_id),
            "Role": "zero-shot validation",
        }
        for doc_id in eligible_ids
    ]
    report_dir.mkdir(parents=True, exist_ok=True)
    details.to_csv(report_dir / "validation_field_results.csv", index=False, encoding="utf-8-sig")
    _write_csv(report_dir / "validation_roster.csv", roster, ["File Name", "Agreement Group", "Role"])
    (report_dir / "validation_metrics.json").write_text(
        json.dumps(
            {
                "protocol": "zero-shot pretrained model; labels are used only after predictions are written",
                "prediction_sha256": frozen_hash,
                "documents_scored": len(eligible_ids),
                "excluded_unmatched_label_rows": sorted(set(labels) - set(files)),
                "excluded_unlabeled_files": sorted(set(files) - set(labels)),
                "excluded_train_test_file_overlap": sorted(overlap),
                "metrics": metrics,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train-dir", type=Path, default=Path("data/train"))
    parser.add_argument("--train-csv", type=Path, default=Path("data/train.csv"))
    parser.add_argument("--predictions", type=Path, default=Path("predictions/train_validation.csv"))
    parser.add_argument("--report-dir", type=Path, default=Path("evaluation/reports/train_validation"))
    args = parser.parse_args()
    print(json.dumps(run_validation(args.train_dir, args.train_csv, args.predictions, args.report_dir), indent=2))


if __name__ == "__main__":
    main()
