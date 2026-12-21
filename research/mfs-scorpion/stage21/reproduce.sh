#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# Fresh stage21 source directory, previous stages restored (see README).
for f in experimental.rom fixtures tests fatall-after; do
 [[ ! -e "$f" && ! -L "$f" ]] || { echo "Existing $f; use fresh source directory." >&2; exit 1; }
done
python3 build-rom.py >build-rom.log
python3 build-run.py
python3 fixtures.py >fixtures.log
r="$PWD"
for b in 0 1 2 3; do
 BASE_ROM="$r/../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN" EXPECTED_KERNEL="$r/../stage8/images/saved-kernel.bin" MGR_PAYLOAD="$r/browser.bin" SCANNER_PAYLOAD="$r/scanner.bin" DIS=1 ./coverage-run ../stage11/target.rom 15 "$b" none '' >"bank$b.dis"
done
python3 audit-refs.py >audit.log
python3 run-tests.py >run-tests.log
python3 fatall-after.py >fatall-after.log
python3 verify.py >verify.log
