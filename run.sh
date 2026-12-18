#!/usr/bin/env bash
set -Eeuo pipefail

PROJECT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

PYTHON_BIN="${PYTHON_BIN:-python3}"
VENV_DIR="${VENV_DIR:-$PROJECT_DIR/venv}"
VENV_PYTHON="$VENV_DIR/bin/python"
REQUIREMENTS_STAMP="$VENV_DIR/.requirements.sha256"

if [[ ! -x "$VENV_PYTHON" ]]; then
    "$PYTHON_BIN" -m venv "$VENV_DIR"
fi

REQUIREMENTS_HASH="$(sha256sum requirements.txt | cut -d ' ' -f 1)"
INSTALLED_HASH=""
if [[ -f "$REQUIREMENTS_STAMP" ]]; then
    read -r INSTALLED_HASH < "$REQUIREMENTS_STAMP"
fi

if [[ "$REQUIREMENTS_HASH" != "$INSTALLED_HASH" ]]; then
    "$VENV_PYTHON" -m pip install -r requirements.txt
    printf '%s\n' "$REQUIREMENTS_HASH" > "$REQUIREMENTS_STAMP"
fi

if ! "$VENV_PYTHON" - <<'PY'
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as playwright:
    raise SystemExit(0 if Path(playwright.chromium.executable_path).is_file() else 1)
PY
then
    "$VENV_PYTHON" -m playwright install chromium
fi

exec "$VENV_PYTHON" "$PROJECT_DIR/script.py"
