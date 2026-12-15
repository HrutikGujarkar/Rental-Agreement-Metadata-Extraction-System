"""Evaluate generated predictions against a labeled CSV........BY HRUTIK."""

import argparse
import json
from pathlib import Path

from src.evaluator import evaluate_predictions


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ground-truth", type=Path, required=True)
    parser.add_argument("--predictions", type=Path, required=True)
    parser.add_argument("--report-dir", type=Path, default=Path("evaluation/reports"))
    args = parser.parse_args()
    details, metrics = evaluate_predictions(args.ground_truth, args.predictions)
    args.report_dir.mkdir(parents=True, exist_ok=True)
    details.to_csv(args.report_dir / "field_results.csv", index=False, encoding="utf-8-sig")
    (args.report_dir / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
