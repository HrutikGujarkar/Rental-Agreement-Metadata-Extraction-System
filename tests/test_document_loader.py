"""Document input validation tests...Hrutik"""

from io import BytesIO

from docx import Document
import pytest

from src.document_loader import extract_document_text
from src import ocr_processor
from PIL import Image


def make_docx() -> bytes:
    doc = Document()
    doc.add_paragraph("Lease terms")
    table = doc.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "Owner"
    table.cell(0, 1).text = "Tenant"
    stream = BytesIO()
    doc.save(stream)
    return stream.getvalue()


def test_docx_reads_paragraph_and_table():
    text = extract_document_text("agreement.docx", make_docx())
    assert "Lease terms" in text
    assert "Owner | Tenant" in text


def test_invalid_extension_is_rejected():
    with pytest.raises(ValueError, match="Unsupported"):
        extract_document_text("agreement.pdf", b"not a pdf")


def test_corrupt_docx_is_rejected():
    with pytest.raises(ValueError, match="corrupted"):
        extract_document_text("agreement.docx", b"bad")


def test_png_ocr_dispatch(monkeypatch):
    image = Image.new("RGB", (100, 100), "white")
    stream = BytesIO()
    image.save(stream, format="PNG")
    monkeypatch.setattr(ocr_processor.pytesseract, "image_to_string", lambda img, config: "scanned lease")
    assert extract_document_text("scan.png", stream.getvalue()) == "scanned lease"
