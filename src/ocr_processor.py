"""Tesseract OCR adapter for PNG scans..BY HRUTIK."""

import os

import pytesseract

from config.settings import settings
from src.image_preprocessing import prepare_image


def extract_png_text(content: bytes) -> str:
    """Run OCR with page segmentation suitable for a document page."""
    if settings.tesseract_cmd:
        pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd
    try:
        return pytesseract.image_to_string(prepare_image(content), config="--psm 3").strip()
    except pytesseract.TesseractNotFoundError as exc:
        raise RuntimeError(
            "Tesseract OCR is not installed or not on PATH. Install Tesseract and set TESSERACT_CMD if needed."
        ) from exc
