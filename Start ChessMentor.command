#!/bin/bash
set -euo pipefail

PROJECT_DIR="$(cd -- "$(dirname -- "$0")" && pwd)"
cd "$PROJECT_DIR"

if ! command -v python3.12 >/dev/null 2>&1; then
  echo "Python 3.12 is required. Install it with: brew install python@3.12"
  read -r -p "Press Return to close this window. " _
  exit 1
fi

STOCKFISH_BIN="$(command -v stockfish || true)"
if [[ -z "$STOCKFISH_BIN" ]]; then
  for candidate in /opt/homebrew/bin/stockfish /usr/local/bin/stockfish; do
    if [[ -x "$candidate" ]]; then
      STOCKFISH_BIN="$candidate"
      break
    fi
  done
fi
if [[ -z "$STOCKFISH_BIN" ]]; then
  echo "Stockfish is required for game analysis. Install it with: brew install stockfish"
  read -r -p "Press Return to close this window. " _
  exit 1
fi
export CHESSMENTOR_STOCKFISH_PATH="$STOCKFISH_BIN"

VENV_DIR="$PROJECT_DIR/.venv312"
if [[ ! -x "$VENV_DIR/bin/python" ]]; then
  python3.12 -m venv "$VENV_DIR"
fi

if ! "$VENV_DIR/bin/python" -c 'import sys; raise SystemExit(sys.version_info < (3, 12))'; then
  echo "The .venv312 environment is not using Python 3.12. Remove that folder and run this launcher again."
  read -r -p "Press Return to close this window. " _
  exit 1
fi

if ! "$VENV_DIR/bin/python" -c 'import requests, chess, zstandard, streamlit; import streamlit.components.v2' >/dev/null 2>&1; then
  "$VENV_DIR/bin/python" -m pip install -r requirements.txt
fi

echo "Starting ChessMentor. Keep this window open while you use the app."
exec "$VENV_DIR/bin/streamlit" run main.py
