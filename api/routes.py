"""It is for FastAPI upload endpoints for single and batch extraction...BY HRUTIK"""

import logging
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile

from config.settings import settings
from src.metadata_schema import Metadata
from src.pipeline import DocumentPipeline

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
app = FastAPI(title="Rental Agreement Metadata Extraction", version="1.0.0")
pipeline = DocumentPipeline()
ALLOWED = {".docx", ".png"}


async def _read_upload(file: UploadFile) -> bytes:
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED:
        raise HTTPException(status_code=415, detail="Only DOCX and PNG files are supported.")
    content = await file.read(settings.max_upload_mb * 1024 * 1024 + 1)
    if len(content) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(status_code=413, detail=f"File exceeds {settings.max_upload_mb} MB.")
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    return content


def _extract(filename: str, content: bytes) -> dict:
    try:
        return pipeline.extract(filename, content).metadata.model_dump()
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        logger.exception("Extraction provider or OCR error for %s", filename)
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Unexpected extraction error for %s", filename)
        raise HTTPException(status_code=500, detail="Document extraction failed.") from exc


@app.get("/health")
def health() -> dict:
    provider_configured = (
        (settings.provider == "openai" and bool(settings.openai_api_key))
        or (settings.provider == "ollama" and bool(settings.ollama_model))
    )
    return {"status": "ok", "provider": settings.provider, "provider_configured": provider_configured}


@app.post("/extract", response_model=Metadata)
async def extract(file: UploadFile = File(...)) -> dict:
    return _extract(file.filename or "upload", await _read_upload(file))


@app.post("/extract/batch")
async def extract_batch(files: list[UploadFile] = File(...)) -> dict:
    if not files:
        raise HTTPException(status_code=400, detail="Upload at least one document.")
    results = []
    for file in files:
        try:
            content = await _read_upload(file)
            results.append({"filename": file.filename, "metadata": _extract(file.filename or "upload", content)})
        except HTTPException as exc:
            results.append({"filename": file.filename, "error": exc.detail})
    return {"results": results}
