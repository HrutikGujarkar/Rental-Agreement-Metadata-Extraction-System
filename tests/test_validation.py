import csv

from src.metadata_schema import ExtractionOutcome, Metadata
from src.evaluator import FIELDS
from scripts import run_validation


def _write_csv(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def test_validation_excludes_file_overlap_and_unmapped_labels(tmp_path, monkeypatch):
    train_dir = tmp_path / "data" / "train"
    test_dir = tmp_path / "data" / "test"
    train_dir.mkdir(parents=True)
    test_dir.mkdir()
    ids = [
        "6683127-House-Rental-Contract-GERALDINE-GALINATO-v2-Page-1",
        "6683129-House-Rental-Contract-Geraldine-Galinato-v2",
        "unmatched",
        "overlap",
    ]
    for doc_id in ids:
        (train_dir / f"{doc_id}.docx").write_bytes(b"document")
    (test_dir / "overlap.png").write_bytes(b"test document")
    labels = []
    for doc_id in (*ids[:2], "overlap", "label_without_file"):
        row = {"File Name": doc_id, **{column: "" for column in FIELDS.values()}}
        row["Aggrement Value"] = "5000"
        labels.append(row)
    train_csv = tmp_path / "data" / "train.csv"
    _write_csv(train_csv, labels)
    called = []

    class StubPipeline:
        def extract(self, filename, content):
            called.append(filename)
            return ExtractionOutcome(metadata=Metadata(agreement_value="5000"))

    monkeypatch.setattr(run_validation, "DocumentPipeline", StubPipeline)
    predictions = tmp_path / "predictions" / "validation.csv"
    reports = tmp_path / "reports"
    metrics = run_validation.run_validation(train_dir, train_csv, predictions, reports)

    assert "overlap.docx" not in called
    assert "unmatched.docx" in called
    assert metrics["overall_micro"]["labeled"] == 2
    assert metrics["overall_micro"]["correct"] == 2
    roster = list(csv.DictReader((reports / "validation_roster.csv").open(encoding="utf-8-sig")))
    assert roster[0]["Agreement Group"] == roster[1]["Agreement Group"] == "geraldine_galinato"
