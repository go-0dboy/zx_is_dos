#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# Requires the built native Xpeccy stand from stage4, generated stage11/12/18/19 inputs,
# including the measured stage19/baseline2 coverage maps and FAT32 fixture.
# Original ROM must be supplied in ../../project_sources under the original filename.
for f in padding.rom restore.rom combined.rom baseline padding restore combined; do
 [[ ! -e "$f" && ! -L "$f" ]] || { echo "Existing $f; use a fresh copy of the source files." >&2; exit 1; }
done
python build-run.py
python make-fat-storage.py
python make-combined.py
python measure.py ../stage19/extended.rom baseline >baseline.log
FAT_MODE=restore python measure.py restore.rom restore >restore.log
CHECK_REGION=1 FAT_MODE=restore python measure.py combined.rom combined >combined.log
r="$PWD"; ORIG=$(realpath ../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN)
for mode in baseline padding restore combined; do
 mkdir -p "$mode/fat32"; flags=()
 case "$mode" in
 baseline) ROM="$r/../stage19/extended.rom";;
 padding) ROM="$r/padding.rom"; flags=(FAT_MODE=padding);;
 restore) ROM="$r/restore.rom"; flags=(FAT_MODE=restore);;
 combined) ROM="$r/combined.rom"; flags=(FAT_MODE=restore CHECK_REGION=1);;
 esac
 (cd "$mode/fat32"; env BASE_ROM="$ORIG" EXPECTED_KERNEL="$r/../stage8/images/saved-kernel.bin" MGR_PAYLOAD="$r/../stage12/probe.bin" GUARD=1 FLOPPY="$r/../stage10/bin/HDDMGR.trd" "${flags[@]}" "$r/fat-run" "$ROM" 15 0 "$r/../stage19/fat-fixture/fat-slave.hdi" 'e>1' >run.log 2>&1)
done
python - <<'PY'
from PIL import Image
from pathlib import Path
for f in Path('.').glob('*/fat32/*.ppm'):
 Image.open(f).save(f.with_suffix('.png'));f.unlink()
PY
python verify.py >verify.log
