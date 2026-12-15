param(
    [string]$Model = "qwen2.5:7b",
    [int]$TimeoutHours = 24
)

$ErrorActionPreference = "Stop"
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$clock = [Diagnostics.Stopwatch]::StartNew()
$modelReady = $false

while ($clock.Elapsed.TotalHours -lt $TimeoutHours) {
    $modelList = & ollama list 2>$null
    if ($LASTEXITCODE -eq 0 -and ($modelList | Where-Object { $_ -match "^\s*$([regex]::Escape($Model))\s" })) {
        $modelReady = $true
        break
    }
    Start-Sleep -Seconds 60
}

if (-not $modelReady) {
    throw "Timed out waiting for Ollama model $Model. No test evaluation was run."
}

$env:EXTRACTION_PROVIDER = "ollama"
$env:OLLAMA_MODEL = $Model
$env:TESSERACT_CMD = "C:\Program Files\Tesseract-OCR\tesseract.exe"
Push-Location $projectRoot
try {
    & python -m scripts.run_predictions --input-dir data/test --output predictions/test_predictions.csv
    if ($LASTEXITCODE -ne 0) {
        throw "Prediction generation failed with exit code $LASTEXITCODE."
    }

    $predictionPath = Join-Path $projectRoot "predictions\test_predictions.csv"
    $frozenHash = (Get-FileHash -LiteralPath $predictionPath -Algorithm SHA256).Hash
    & python -m evaluation.evaluate --ground-truth data/test.csv --predictions predictions/test_predictions.csv
    if ($LASTEXITCODE -ne 0) {
        throw "Evaluation failed with exit code $LASTEXITCODE."
    }
    $afterHash = (Get-FileHash -LiteralPath $predictionPath -Algorithm SHA256).Hash
    if ($frozenHash -ne $afterHash) {
        throw "Prediction file changed during evaluation; report is not considered valid."
    }
}
finally {
    Pop-Location
}
