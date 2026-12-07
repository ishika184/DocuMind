#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
python3 -c "import sys; sys.exit(sys.version_info < (3,10))" || { echo "Python 3.10+ required"; exit 1; }
[ -x .venv/bin/python ] || python3 -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/python -m documind.cli
.venv/bin/python -m documind.web
