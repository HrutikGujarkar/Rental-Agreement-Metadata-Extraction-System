"""Print dataset file counts and metadata-to-document mapping issues...BY HRUTIK."""

import csv
from pathlib import Path


def main() -> None:
    for split in ("train", "test"):
        folder = Path("data") / split
        with (Path("data") / f"{split}.csv").open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        ids = {row["File Name"] for row in rows}
        files = [path for path in folder.iterdir() if path.is_file()]
        actual_ids = {path.name.removesuffix(".pdf.docx") if path.name.lower().endswith(".pdf.docx") else path.stem for path in files}
        print(f"{split}: rows={len(rows)}, files={len(files)}, labels_without_file={sorted(ids - actual_ids)}, files_without_label={sorted(actual_ids - ids)}")
        print(f"  duplicate metadata IDs: {len(ids) != len(rows)}")


if __name__ == "__main__":
    main()
