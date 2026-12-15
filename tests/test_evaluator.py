"""Exact-match scoring behavior....Hrutik."""

import pandas as pd
import pytest

from src.evaluator import FIELDS, evaluate_predictions


def test_exact_match_and_missing_counts(tmp_path):
    truth = {"File Name": "one"}
    pred = {"File Name": "one"}
    for idx, label in enumerate(FIELDS.values()):
        truth[label] = "same" if idx < 2 else ""
        pred[list(FIELDS)[idx]] = "same" if idx == 0 else ""
    truth_path = tmp_path / "truth.csv"
    pred_path = tmp_path / "pred.csv"
    pd.DataFrame([truth]).to_csv(truth_path, index=False)
    pd.DataFrame([pred]).to_csv(pred_path, index=False)
    details, metrics = evaluate_predictions(truth_path, pred_path)
    assert metrics["agreement_value"]["recall"] == 1
    assert metrics["agreement_start_date"]["missing"] == 1
    assert metrics["overall_micro"]["recall"] == 0.5
    assert details.iloc[0]["agreement_start_date_status"] == "missing"


def test_duplicate_ground_truth_document_ids_are_rejected(tmp_path):
    truth = pd.DataFrame([{"File Name": "one"}, {"File Name": "one"}])
    predictions = pd.DataFrame([{"File Name": "one"}])
    for column in FIELDS.values():
        truth[column] = ""
    truth_path = tmp_path / "truth.csv"
    predictions_path = tmp_path / "predictions.csv"
    truth.to_csv(truth_path, index=False)
    predictions.to_csv(predictions_path, index=False)
    with pytest.raises(ValueError, match="duplicate document IDs"):
        evaluate_predictions(truth_path, predictions_path)
