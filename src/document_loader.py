"""Validate supported inputs and dispatch to the appropriate text reader..BY HRUTIK."""

from pathlib import Path

from src.docx_processor import extract_docx_text
from src.ocr_processor import extract_png_text

SUPPORTED_SUFFIXES = {".docx", ".png"}


def extract_document_text(filename: str, content: bytes) -> str:
    """Return readable text from a supported DOCX or PNG payload."""
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED_SUFFIXES:
        raise ValueError("Unsupported file type. Upload a DOCX or PNG file.")
    if not content:
        raise ValueError("The uploaded document is empty.")
    if suffix == ".docx":
        try:
            return extract_docx_text(content)
        except Exception as exc:
            raise ValueError("The DOCX document is invalid or corrupted.") from exc
    return extract_png_text(content)
