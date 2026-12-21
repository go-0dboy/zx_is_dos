#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# Fresh stage19 adjacent to restored stages 4,8,9,10,11,12,13,18. No physical drives.
for f in extended.rom experimental-storage.rom fat-fixture baseline2 candidate; do [[ ! -e "$f" && ! -L "$f" ]] || { echo "Existing $f"; exit 1; }; done
python ../stage12/patch-rom.py ../stage11/target.rom extended.rom --extended
python build-run.py
r="$PWD"; ORIG=$(realpath ../../project_sources/*Pentagon*)
BASE_ROM="$ORIG" EXPECTED_KERNEL="$r/../stage8/images/saved-kernel.bin" MGR_PAYLOAD="$r/../stage12/probe.bin" DIS=1 ./coverage-run ../stage11/target.rom 15 2 none '' >bank2.dis
python make-storage.py
python measure.py extended.rom baseline2 >baseline2.log
CHECK_REGION=1 python measure.py experimental-storage.rom candidate >candidate.log
mkdir fat-fixture; cp ../stage13/source.trd fat-fixture/source.trd
(cd fat-fixture && python ../../stage9/src/make_fat_fixture.py)
sha256sum fat-fixture/fat-slave.hdi >fat-fixture/before.sha256
for mode in baseline2 candidate; do
 mkdir -p "$mode/fat32"
 if [[ "$mode" == candidate ]]; then ROM="$r/experimental-storage.rom"; CHECK=(CHECK_REGION=1); else ROM="$r/extended.rom"; CHECK=(); fi
 (cd "$mode/fat32"; env BASE_ROM="$ORIG" EXPECTED_KERNEL="$r/../stage8/images/saved-kernel.bin" MGR_PAYLOAD="$r/../stage12/probe.bin" GUARD=1 FLOPPY="$r/../stage10/bin/HDDMGR.trd" "${CHECK[@]}" "$r/coverage-run" "$ROM" 15 0 "$r/fat-fixture/fat-slave.hdi" e >run.log 2>&1)
done
python - <<'PY'
from PIL import Image
from pathlib import Path
for d in ['baseline2','candidate']:
 for f in (Path(d)/'fat32').glob('*.ppm'):
  Image.open(f).save(f.with_suffix('.png'));f.unlink()
PY
sha256sum -c fat-fixture/before.sha256
python verify.py >verify.log
