#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# Previous stages restored and generated exactly as Lab21. No physical disk devices.
for f in packed.rom split.rom tests tests-split bridge-check; do
 [[ ! -e "$f" && ! -L "$f" ]] || { echo "Existing $f; use a fresh directory" >&2; exit 1; }
done
python3 make-basic.py
python3 build-packed.py >build-packed.log
python3 build-split.py >build-split.log
python3 build-run.py
python3 build-run.py --packed
python3 build-run.py --split
python3 run-suite.py >run-suite.log
python3 run-split.py >run-split.log
python3 bridge-check.py >bridge-check.log
python3 audit.py >audit.log
python3 verify.py >verify.log
