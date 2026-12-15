"""End-to-end document parsing and semantic extraction..BY HRUTIK."""

from src.document_loader import extract_document_text
from src.metadata_schema import ExtractionOutcome
from src.semantic_extractor import SemanticExtractor


class DocumentPipeline:
    """Reusable extraction pipeline for files and API uploads."""

    def __init__(self, extractor: SemanticExtractor | None = None):
        self.extractor = extractor or SemanticExtractor()

    def extract(self, filename: str, content: bytes) -> ExtractionOutcome:
        text = extract_document_text(filename, content)
        outcome = self.extractor.extract(text)
        if not text.strip():
            outcome.warnings.append("Document text extraction returned no content.")
        return outcome
