#!/usr/bin/env bash
set -euo pipefail
# Use a NEW directory; only original source and ROM ZIP archives are inputs.
if [[ $# != 2 ]]; then echo "Usage: $0 /path/to/Xpeccy.zip /path/to/ProfRom.zip"; exit 2; fi
DIR=$(cd "$(dirname "$0")" && pwd)
WORK=$(mktemp -d "$PWD/mfs-repro.XXXXXX")
unzip -q "$1" -d "$WORK"
unzip -q "$2" -d "$WORK"
cd "$WORK"
cp -r "$DIR/headless" .
patch -p1 < "$DIR/trace.patch"
python3 headless/build.py >build.log 2>&1
python3 - <<'PY'
import struct
with open('blank.hdi','wb') as f:
 f.write(struct.pack('<8I',0,0,512,128*16*63*512,512,63,16,128))
 f.truncate(512+128*16*63*512)
PY
sha256sum blank.hdi >blank-before.sha256
headless/xpeccy-headless scorp-keys ProfRomZS256_v4n.rom 0 3000000 genuine.ppm blank.hdi 0 'E.~.h,' >genuine.log 2>genuine-ata.log
headless/xpeccy-headless scorp-keys ProfRomZS256_v4n.rom 0 3000000 hboot.ppm blank.hdi 0 'v,v,E,.?' >hboot.log 2>hboot-ata.log
sha256sum blank.hdi >blank-after.sha256
cmp blank-before.sha256 blank-after.sha256
cp --sparse=always blank.hdi probe-only.hdi
SCORP_SMUC_PROBE=1 SCORP_SMUC_WRITE_TEST=1 headless/xpeccy-headless scorp-keys ProfRomZS256_v4n.rom 0 0 probe.ppm probe-only.hdi 0 '' >probe-rw.log 2>probe-rw-ata.log
python3 - <<'PY'
from pathlib import Path
for name in ['blank.hdi','probe-only.hdi']:
 with Path(name).open('rb') as f:
  h=f.read(512); a=[]
  for i,s in enumerate(iter(lambda:f.read(512),b'')):
   if any(s):a.append(i)
  print(name,'nonzero LBA:',a)
  assert a==([] if name=='blank.hdi' else [17])
  if name=='probe-only.hdi':
   f.seek(512+17*512);s=f.read(512);assert s==bytes(v for n in range(256) for v in [n,n^0xa5])
PY
echo "Results: $WORK"
