#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

PYTHON="${PYTHON:-python3}"

"$PYTHON" -m venv .venv
".venv/bin/python" -m pip install --upgrade pip
".venv/bin/python" -m pip install .

echo
echo "Time Punch installed."
echo "TUI: .venv/bin/time-punch-tui"
echo "CLI: .venv/bin/time-punch --help"
