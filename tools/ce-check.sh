#!/usr/bin/env bash
# The cell's own checks, then the Factory seed's: rebuild site/ from data/, check the data and pages,
# refresh the film manifest, then run tools/check.sh (every check the deploy runs).
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tools/build.py
python3 tools/film_manifest.py
python3 tools/check.py
bash tools/check.sh "$@"
