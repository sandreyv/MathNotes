#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="$ROOT_DIR/.venv-science"
PYTHON_BIN="${PYTHON_BIN:-python3.11}"

if command -v uv >/dev/null 2>&1; then
  uv venv "$VENV_DIR" --python "$PYTHON_BIN"
  uv pip install --python "$VENV_DIR/bin/python" -r "$ROOT_DIR/server-science/requirements.txt"
else
  "$PYTHON_BIN" -m venv "$VENV_DIR"
  "$VENV_DIR/bin/python" -m pip install --upgrade pip
  "$VENV_DIR/bin/python" -m pip install -r "$ROOT_DIR/server-science/requirements.txt"
fi

"$VENV_DIR/bin/python" "$ROOT_DIR/server-science/smoke.py"
