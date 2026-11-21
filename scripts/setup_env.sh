#!/usr/bin/env bash
set -euo pipefail

echo "=== Setting up colab-mcp-starter (.venv) ==="

if [ ! -d ".venv" ]; then
  python3 -m venv .venv
fi

PY=".venv/bin/python"

echo "[1/3] Upgrading pip..."
"$PY" -m pip install --upgrade pip

echo "[2/3] Installing Google Colab fork of jupyter-kernel-client & google-colab-cli..."
"$PY" -m pip install "git+https://github.com/googlecolab/jupyter-kernel-client.git"
"$PY" -m pip install "git+https://github.com/googlecolab/google-colab-cli.git"

echo "[3/3] Installing colab-mcp-starter in editable mode..."
"$PY" -m pip install --no-deps -e .

echo ""
echo "[OK] Setup complete!"
echo "Next step: run .venv/bin/colab sessions to complete OAuth login."
