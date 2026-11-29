#!/usr/bin/env bash
# Build all reader formats from one manuscript and the same pinned datasets.
set -euo pipefail
cd "$(dirname "$0")/.."
export MPLBACKEND=Agg
export PYTHONHASHSEED=0
export SOURCE_DATE_EPOCH="${SOURCE_DATE_EPOCH:-1795910400}"
export WON_OUTPUT_DIR="${WON_OUTPUT_DIR:-$PWD/outputs}"
mkdir -p "$WON_OUTPUT_DIR"
python build/parse_manuscript.py
python build/check_consistency.py
python build/build_pdf.py
python build/build_cover.py
python build/build_html.py
python build/build_audio.py
python build/build_narration.py
