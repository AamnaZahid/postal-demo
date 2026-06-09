$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Created .env from .env.example — add your POSTAL_API_KEY before sending." -ForegroundColor Yellow
}

if (-not (Test-Path ".venv")) {
    python -m venv .venv
    .\.venv\Scripts\pip install -r requirements.txt
}

Write-Host "Starting demo at http://localhost:8080" -ForegroundColor Green
.\.venv\Scripts\python.exe app.py
