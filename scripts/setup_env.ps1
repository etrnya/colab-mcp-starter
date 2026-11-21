# Windows One-Click Environment Setup for colab-mcp-starter
# Handles Google's jupyter-kernel-client source override when `uv` is not installed.

$ErrorActionPreference = "Stop"

Write-Host "=== Setting up colab-mcp-starter (.venv) ===" -ForegroundColor Cyan

if (-not (Test-Path ".venv")) {
    python -m venv .venv
}

$py = ".\.venv\Scripts\python.exe"

Write-Host "[1/3] Upgrading pip via python -m pip (avoids Windows pip.exe self-lock)..." -ForegroundColor Yellow
& $py -m pip install --upgrade pip

Write-Host "[2/3] Installing Google Colab fork of jupyter-kernel-client & google-colab-cli..." -ForegroundColor Yellow
& $py -m pip install "git+https://github.com/googlecolab/jupyter-kernel-client.git"
& $py -m pip install "git+https://github.com/googlecolab/google-colab-cli.git"

Write-Host "[3/3] Installing colab-mcp-starter in editable mode..." -ForegroundColor Yellow
& $py -m pip install --no-deps -e .

Write-Host "`n[OK] Setup complete!" -ForegroundColor Green
Write-Host "Next step: run .\.venv\Scripts\colab.exe sessions (or double-click scripts\login_colab.bat) to sign in." -ForegroundColor Cyan
