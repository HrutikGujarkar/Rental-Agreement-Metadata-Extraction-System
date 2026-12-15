"""HTTP contract tests using a synthetic DOCX and a stub pipeline....by Hrutik"""

from io import BytesIO

from docx import Document
from fastapi.testclient import TestClient

from api import routes
from src.metadata_schema import ExtractionOutcome, Metadata


def test_health_endpoint():
    client = TestClient(routes.app)
    assert client.get("/health").json()["status"] == "ok"


def test_extract_response_has_six_fields(monkeypatch):
    doc = Document()
    doc.add_paragraph("Simple lease")
    stream = BytesIO()
    doc.save(stream)

    class Stub:
        def extract(self, filename, content):
            return ExtractionOutcome(metadata=Metadata(agreement_value="100"))

    monkeypatch.setattr(routes, "pipeline", Stub())
    client = TestClient(routes.app)
    response = client.post("/extract", files={"file": ("lease.docx", stream.getvalue(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")})
    assert response.status_code == 200
    assert len(response.json()) == 6
    assert response.json()["agreement_value"] == "100"


def test_rejects_unsupported_upload():
    client = TestClient(routes.app)
    response = client.post("/extract", files={"file": ("lease.pdf", b"pdf", "application/pdf")})
    assert response.status_code == 415


def test_batch_returns_results_and_per_file_errors(monkeypatch):
    doc = Document()
    doc.add_paragraph("Simple lease")
    stream = BytesIO()
    doc.save(stream)

    class Stub:
        def extract(self, filename, content):
            return ExtractionOutcome(metadata=Metadata(party_one="Owner"))

    monkeypatch.setattr(routes, "pipeline", Stub())
    client = TestClient(routes.app)
    response = client.post(
        "/extract/batch",
        files=[
            ("files", ("valid.docx", stream.getvalue(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")),
            ("files", ("invalid.pdf", b"pdf", "application/pdf")),
        ],
    )
    assert response.status_code == 200
    results = response.json()["results"]
    assert results[0]["metadata"]["party_one"] == "Owner"
    assert "error" in results[1]
