"""Generate test predictions by enumerating files without reading CSV labels....by hrutik"""

import argparse
import csv
from pathlib import Path

from src.pipeline import DocumentPipeline


def document_id(path: Path) -> str:
    if path.name.lower().endswith(".pdf.docx"):
        return path.name[:-len(".pdf.docx")]
    return path.stem


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=Path("data/test"))
    parser.add_argument("--output", type=Path, default=Path("predictions/test_predictions.csv"))
    args = parser.parse_args()
    paths = sorted(p for p in args.input_dir.iterdir() if p.is_file() and p.suffix.lower() in {".docx", ".png"})
    if not paths:
        raise SystemExit(f"No DOCX or PNG files found in {args.input_dir}")
    pipeline = DocumentPipeline()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fields = ["agreement_value", "agreement_start_date", "agreement_end_date", "renewal_notice_days", "party_one", "party_two"]
    with args.output.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=["File Name", *fields])
        writer.writeheader()
        for path in paths:
            try:
                result = pipeline.extract(path.name, path.read_bytes()).metadata.model_dump()
            except Exception as exc:
                print(f"ERROR {path.name}: {exc}")
                result = {field: None for field in fields}
            writer.writerow({"File Name": document_id(path), **result})
            print(f"Processed {path.name}")
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
