# Rental Agreement Metadata Extraction System

An AI-powered Document Intelligence System that automatically extracts structured metadata from rental agreements in DOCX and scanned PNG formats using OCR and Large Language Models (LLMs).

The system supports semantic document understanding, batch processing, REST API integration, an interactive Streamlit interface, and automated evaluation.

## 1. Project Overview

Rental agreements contain important information distributed across different sections, tables, and document layouts. Manually identifying and extracting this information is time-consuming and error-prone.

This project automates the process using document processing, OCR, and semantic AI extraction.

### Objectives

- Automate rental agreement metadata extraction.
- Support DOCX and scanned PNG documents.
- Extract information based on semantic meaning rather than fixed keywords or regular expressions.
- Handle different document structures and layouts.
- Support missing, ambiguous, and conflicting information.
- Provide structured JSON responses.
- Evaluate extraction performance against ground-truth metadata.

## 2. Metadata Fields

The system extracts the following six fields:

| Field | Description |
|---|---|
| Agreement Value | Monthly rental amount |
| Start Date | Agreement commencement date |
| End Date | Agreement expiration date |
| Renewal Notice | Renewal notice period in days |
| Party One | First contracting party |
| Party Two | Second contracting party |

The system returns null when information cannot be reliably identified.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Document Processing | python-docx |
| Image Processing | Pillow |
| OCR | Tesseract OCR |
| Semantic Extraction | OpenAI / Ollama LLM |
| Backend | FastAPI |
| Frontend | Streamlit |
| Data Processing | Pandas |
| Data Validation | Pydantic |
| Testing | Pytest |
| Development Environment | VS Code |
| Version Control | Git and GitHub |

## 4. System Architecture

The application follows a modular document-processing architecture.

### Processing Pipeline

1. Document Upload
2. File Type Validation
3. Document Text Extraction
4. Image Preprocessing
5. OCR Processing
6. Semantic AI Extraction
7. Metadata Validation
8. Structured JSON Generation
9. API Response / CSV Export
10. Evaluation and Performance Reporting

### Architecture Explanation

**Step 1: Document Upload**

The user uploads a rental agreement in DOCX or PNG format.

**Step 2: Document Validation**

The document loader validates the file extension and supported input format.

**Step 3: DOCX Processing**

The system extracts paragraphs and table content using python-docx while maintaining document order.

**Step 4: Image Preprocessing**

For PNG documents, Pillow performs:
- Grayscale conversion.
- Contrast enhancement.
- Image sharpening.

**Step 5: OCR Processing**

Tesseract OCR converts scanned document images into machine-readable text.

**Step 6: Semantic AI Extraction**

The extracted document text is passed to a configured LLM provider.

The model understands the context and identifies the six required metadata fields.

The extraction process distinguishes between:
- Monthly rent and security deposits.
- Agreement commencement and signing dates.
- Renewal notice and termination notice.
- Party One and Party Two.

The system uses structured JSON output and retains evidence and confidence information internally.

**Step 7: Metadata Validation**

Pydantic validates the extracted metadata structure. Unavailable or uncertain information is represented as null.

**Step 8: Output Generation**

The final result is returned as structured JSON or exported for evaluation.

## 5. Project Dataset

The supplied assignment dataset contains:

- 10 training documents.
- 4 test documents.
- 9 DOCX files.
- 5 PNG scans.

The dataset also contains inconsistencies, overlapping agreements, missing document-label mappings, and conflicting metadata.

These issues are handled carefully to avoid data leakage and misleading evaluation results.

No model is trained from scratch because the available training dataset is too small for reliable fine-tuning.

## 6. Project Structure

The project is organized into modular components:

```text
rental-agreement-metadata-extraction/
│
├── api/
│   └── routes.py
│
├── config/
│   └── settings.py
│
├── src/
│   ├── document_loader.py
│   ├── docx_processor.py
│   ├── image_preprocessing.py
│   ├── ocr_processor.py
│   ├── metadata_schema.py
│   ├── pipeline.py
│   ├── semantic_extractor.py
│   └── evaluator.py
│
├── evaluation/
│   └── evaluate.py
│
├── scripts/
│   ├── inspect_dataset.py
│   ├── run_predictions.py
│   ├── run_validation.py
│   └── run_local_after_model.ps1
│
├── tests/
│
├── data/
│   ├── train/
│   └── test/
│
├── predictions/
│
├── app.py
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 7. Installation and Setup

### Prerequisites

- Python 3.11
- Visual Studio Code
- Git
- Tesseract OCR
- Ollama (optional, for local LLM inference)

### Step 1: Clone the Repository

```bash
git clone https://github.com/HrutikGujarkar/rental-agreement-metadata-extraction.git

cd rental-agreement-metadata-extraction
```

### Step 2: Create a Virtual Environment

```powershell
py -3.11 -m venv .venv

.\.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
python -m pip install --upgrade pip

pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create the environment configuration file:

```powershell
Copy-Item .env.example .env
```

Never commit your actual `.env` file or API credentials.

### Step 5: Install Tesseract OCR

Install Tesseract OCR separately on Windows.

Ensure that `tesseract.exe` is available in the system PATH.

If required, configure its location:

```env
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
```

## 8. LLM Configuration

The application supports configurable semantic extraction providers.

### Option A: Ollama (Local LLM)

Install Ollama and download the model:

```bash
ollama pull qwen2.5:7b
```

Configure `.env`:

```env
EXTRACTION_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:7b
```

Start the Ollama service before running extraction.

### Option B: OpenAI API

Configure `.env`:

```env
EXTRACTION_PROVIDER=openai
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=gpt-4o-mini
```

The OpenAI provider requires valid credentials and internet access.

### Default Configuration

```env
EXTRACTION_PROVIDER=none
```

In this mode, the application does not send document text to an external model and returns null metadata with a configuration warning.

## 9. Running the Application

### Start the Streamlit Frontend

```bash
streamlit run app.py
```

The interface allows users to upload documents and view extracted metadata.

### Start the FastAPI Backend

Open another terminal:

```bash
uvicorn main:app --reload
```

API base URL:

```text
http://127.0.0.1:8000
```

Swagger API documentation:

```text
http://127.0.0.1:8000/docs
```

Health endpoint:

```text
http://127.0.0.1:8000/health
```

## 10. API Usage

### Single Document Extraction

Endpoint:

```http
POST /extract
```

Example:

```powershell
curl.exe -X POST "http://127.0.0.1:8000/extract" `
-F "file=@data/test/228094620-Rental-Agreement.pdf.docx"
```

### Batch Document Extraction

Endpoint:

```http
POST /extract/batch
```

Example:

```powershell
curl.exe -X POST "http://127.0.0.1:8000/extract/batch" `
-F "files=@data/test/228094620-Rental-Agreement.pdf.docx" `
-F "files=@data/test/24158401-Rental-Agreement.png"
```

Successful extraction returns the six metadata fields. Batch responses also identify the corresponding filename and any processing errors.

## 11. Example Output

```json
{
  "agreement_value": "15000",
  "start_date": "01 January 2025",
  "end_date": "31 December 2025",
  "renewal_notice": "30",
  "party_one": "John Doe",
  "party_two": "Jane Smith"
}
```

*Illustrative output only. Actual values depend on the uploaded agreement.*

## 12. Batch Prediction and Evaluation

The project includes scripts for generating predictions and evaluating extraction performance.

### Generate Test Predictions

```bash
python -m scripts.run_predictions --input-dir data/test --output predictions/test_predictions.csv
```

This process reads the test documents without loading test labels.

### Evaluate Test Predictions

After generating and freezing predictions:

```bash
python -m evaluation.evaluate --ground-truth data/test.csv --predictions predictions/test_predictions.csv
```

Evaluation reports are generated in:

```text
evaluation/reports/
    field_results.csv
    metrics.json
```

### Training Dataset Validation

```bash
python -m scripts.run_validation
```

This performs zero-shot validation using the configured pretrained model and eligible training documents.

Results are stored in:

```text
predictions/train_validation.csv

evaluation/reports/train_validation/
```

### Evaluation Methodology

The evaluation process includes:

- Field-level exact-match comparison.
- Correct extraction counts.
- Missing prediction identification.
- Unlabeled field identification.
- Field-level recall.
- Overall micro recall.

Blank ground-truth fields are excluded from the recall denominator, while missing predictions count as incorrect.

No test labels are used for prompt tuning or prediction generation.

## 13. Testing

Execute the automated test suite:

```bash
python -m pytest
```

Inspect dataset and metadata mappings:

```bash
python -m scripts.inspect_dataset
```

The tests cover:

- DOCX paragraph extraction.
- DOCX table extraction.
- Invalid file handling.
- Metadata schema validation.
- Disabled-provider behavior.
- Evaluation calculations.
- API health endpoint.
- File upload validation.
- Unsupported file type rejection.

## 14. Security and Reliability

The system incorporates the following considerations:

- File type validation.
- Configurable upload size limits.
- Structured output validation.
- Temporary upload processing without persistent temporary files.
- Environment-based API credentials.
- Local OCR processing.
- Optional local LLM inference.
- Null handling for unavailable metadata.
- Separation of test documents and test labels during prediction.

Never commit API keys or sensitive agreement documents to a public repository.


## 16. Future Enhancements

- Support PDF and multi-page document processing.
- Introduce human-in-the-loop verification.
- Add confidence-based extraction review.
- Improve OCR accuracy for low-quality scans.
- Evaluate larger agreement datasets.
- Add additional local vision-language model providers.
- Introduce advanced document classification.
- Build an analytics dashboard for extraction performance.

## 17. Development Workflow

The project development process followed these stages:

1. Analyzed the company assignment requirements.
2. Inspected the supplied dataset and document formats.
3. Designed a modular document-processing architecture.
4. Implemented DOCX text and table extraction.
5. Implemented image preprocessing and OCR.
6. Integrated configurable semantic LLM extraction.
7. Implemented structured metadata validation.
8. Developed FastAPI endpoints.
9. Developed the Streamlit user interface.
10. Implemented batch prediction functionality.
11. Developed evaluation and validation scripts.
12. Added automated tests.
13. Documented setup, execution, and evaluation procedures.
14. Prepared the project for GitHub version control.

## 18. Author

**Hrutik Gujarkar**

B.Tech – Artificial Intelligence and Data Science

GitHub: [HrutikGujarkar](https://github.com/HrutikGujarkar)

---

**Project:** Rental Agreement Metadata Extraction System

**Category:** Artificial Intelligence | Machine Learning | Document Intelligence | Generative AI
