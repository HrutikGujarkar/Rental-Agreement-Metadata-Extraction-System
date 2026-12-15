# Rental Agreement Metadata Extraction

An extensible document intelligence project for extracting six fields from rental agreements in DOCX and scanned PNG format. It separates document reading from semantic extraction, supports batch processing, exposes a FastAPI service, and includes a Streamlit interface and exact-match evaluator.

## Problem and dataset

The task is to identify monthly agreement value, agreement start and end dates, renewal notice in days, and both contracting parties, across differing agreement layouts. The provided archive contains 10 training documents and 4 test documents: 9 DOCX files and 5 PNG scans. `assignment-details.pdf` is included at the repository root.

The data has significant quality constraints:

- `6683127...` and `6683129...` are overlapping versions of the same Geraldine Galinato agreement; keep them in the same validation group.
- Training file/label IDs do not fully align: the metadata row for `24158401-Rental-Agreement` has no training file, while `46239065-Standard-Rental-Agreement-Rental-With-Performance-Fee.docx` has no matching training CSV row. Do not infer labels from filenames or silently reassign either item.
- `24158401-Rental-Agreement` appears in both CSVs, but the document exists only under `data/test/`. Its labels duplicate the training CSV row. The document is never read from training and must not be used for validation.
- Some labels contain impossible dates (for example, 31 November) and some document text conflicts internally or with labels. Preserve these discrepancies for transparent evaluation.
- Party names and spacing vary; exact-match scoring remains sensitive to those differences.

The dataset is retained as supplied. No model is trained from scratch; ten training examples are insufficient for a meaningful generalizable fine-tune.

## Architecture and methodology

1. **Input:** `src/document_loader.py` validates `.docx` and `.png` files.
2. **Document reading:** DOCX paragraphs and tables are extracted in document order with `python-docx`. PNG images are grayscaled, contrast adjusted, lightly sharpened, and passed to Tesseract OCR.
3. **Semantic extraction:** `src/semantic_extractor.py` sends the complete extracted text to a configurable OpenAI chat-completion model only when `EXTRACTION_PROVIDER=openai` and an API key are configured. Both OpenAI and Ollama use a strict JSON schema for the six metadata values and their internal evidence/confidence fields. The prompt distinguishes rent from deposits, commencement from signing dates, renewal from termination notice, and the two parties. Uncertain or unavailable fields should be null. Evidence and confidence are retained internally and validated before use.
4. **Output:** The evaluation/API metadata object contains exactly six fields. Extracted values remain strings; no automatic normalization silently changes names or dates.
5. **Evaluation:** `src/evaluator.py` performs field-by-field exact string comparison. Blank ground-truth cells are reported as unlabeled and excluded from the recall denominator. Missing predictions count as incorrect/unextracted. The micro recall aggregates all labeled field/document pairs.

By default, `EXTRACTION_PROVIDER=none`; no agreement text leaves the machine. In this mode, the pipeline returns null fields and a configuration warning. Configure a provider deliberately before expecting semantic predictions. OCR is local. The semantic provider can be OpenAI or a local Ollama server; Ollama's chat endpoint accepts JSON schema constraints, which this project uses for the returned structure ([chat API](https://docs.ollama.com/api/chat), [structured outputs](https://docs.ollama.com/capabilities/structured-outputs)).

## Technology

Python, python-docx, Pillow, Tesseract/pytesseract, OpenAI Python SDK (optional semantic provider), FastAPI, Streamlit, pandas, Pydantic, pytest.

## Windows setup (VS Code PowerShell)

From the repository folder:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Install the Tesseract OCR Windows installer separately and ensure `tesseract.exe` is on `PATH`. If it is elsewhere, set its full path in `.env`, for example:

```dotenv
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
```

To use a local Ollama model, the app must be running locally and the model must be downloaded. For the example model, Ollama lists a 4.7 GB download ([model page](https://ollama.com/library/qwen2.5:7b)):

```powershell
ollama pull qwen2.5:7b
```

Then set in `.env`:

```dotenv
EXTRACTION_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:7b
```

Ollama inference is local when the base URL points to localhost. To use an external OpenAI model instead, configure credentials and provider in `.env`:

```dotenv
EXTRACTION_PROVIDER=openai
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=gpt-4o-mini
```

The model/provider incurs external processing and provider charges. Keep `EXTRACTION_PROVIDER=none` when documents must remain local. Never commit `.env`.

## Run the application

Start the Streamlit interface:

```powershell
streamlit run app.py
```

Start the API in a second terminal:

```powershell
uvicorn main:app --reload
```

Health endpoint: `http://127.0.0.1:8000/health`. Swagger UI: `http://127.0.0.1:8000/docs`.

Example single-file request:

```powershell
curl.exe -X POST "http://127.0.0.1:8000/extract" -F "file=@data/test/228094620-Rental-Agreement.pdf.docx"
```

Batch endpoint accepts repeated `files` form parts:

```powershell
curl.exe -X POST "http://127.0.0.1:8000/extract/batch" -F "files=@data/test/228094620-Rental-Agreement.pdf.docx" -F "files=@data/test/24158401-Rental-Agreement.png"
```

API responses for successful extraction contain exactly the six metadata fields. Batch responses include each filename and either its six-field metadata object or an error. Uploads are size-limited by `MAX_UPLOAD_MB`; no persistent temporary upload files are created.

## Batch predictions and evaluation

Generate predictions from documents only. `scripts/run_predictions.py` enumerates files in `data/test/`; it does not load `test.csv`:

```powershell
python -m scripts.run_predictions --input-dir data/test --output predictions/test_predictions.csv
```

Review and freeze that output before evaluating it against labels:

```powershell
python -m evaluation.evaluate --ground-truth data/test.csv --predictions predictions/test_predictions.csv
```

Detailed per-document/field outcomes are written to `evaluation/reports/field_results.csv`; summary counts and recalls go to `evaluation/reports/metrics.json`. Reports are generated from actual predictions, not hardcoded. The prediction script uses null values when extraction fails. A missing output row is also counted as missing.

Run zero-shot validation against training documents with:

```powershell
python -m scripts.run_validation
```

The validation script predicts documents before it reads `train.csv` labels, excludes any training file also present in `data/test/`, scores only files with matching training metadata, and never reads `test.csv`. The two overlapping Geraldine documents are listed as one agreement group in `evaluation/reports/train_validation/validation_roster.csv`, so reviewers can identify that they are not independent examples. The exact-match document metrics still count both files, and should be interpreted cautiously. Predictions are written to `predictions/train_validation.csv`; detailed outcomes and metrics are written to `evaluation/reports/train_validation/validation_field_results.csv` and `evaluation/reports/train_validation/validation_metrics.json`. This is zero-shot evaluation of the configured pretrained provider, not cross-validation or a fine-tuning result.

Do not use test labels for prompt examples, tuning, or predictions. Generate and freeze test predictions before running the test evaluation command above.

For a long-running local model download, `scripts/run_local_after_model.ps1` waits up to 24 hours for the configured Ollama model, generates test predictions from files, then evaluates the completed prediction CSV and checks its hash stayed unchanged during evaluation.

### Current metric status

No measured recall is published in this repository yet. Metrics should only be reported after a configured model has generated and frozen predictions. The default disabled-provider mode returns nulls and is intended for safe setup and API testing, not as an extraction result. The configured provider must also be available at runtime; choosing Ollama in `.env` does not install its model or start the Ollama service.

## Tests and dataset audit

Run tests:

```powershell
python -m pytest
```

Inspect metadata/file mapping:

```powershell
python -m scripts.inspect_dataset
```

Tests cover DOCX paragraphs and tables, invalid input, schema shape, disabled-provider behavior, evaluation counts, API health, upload response schema, and file type rejection. OCR quality and semantic extraction accuracy depend on the local Tesseract installation and configured model provider; they require representative real scans and model credentials for meaningful end-to-end evaluation.

## Limitations and next steps

- Training data is extremely small, duplicated, and inconsistently labeled; this project deliberately does not claim fine-tuning or validated generalization.
- OCR can misread names, amounts, and dates, especially in low quality scans. Tesseract must be installed separately.
- The OpenAI adapter is optional and requires network access, credentials, and review of the provider's data handling terms. Provider output can still be wrong; evidence and confidence are diagnostic, not a guarantee.
- Single PNG files represent one page; multi-page scans should be supplied as separate page images or extended with a PDF/page ingestion adapter.
- There is not yet a labeled ground-truth adjudication set. Resolve invalid/conflicting labels before treating test recall as a model quality estimate.

Future work: add OCR confidence feedback and human review, validate on a larger agreement-level split, adjudicate ground truth, measure OCR and field-level errors separately, and add configurable local vision-language model providers for deployments that cannot send document text externally.
