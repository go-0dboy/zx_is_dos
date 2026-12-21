#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 2 ]]; then echo "Usage: $0 /absolute/path/Xpeccy.zip /absolute/path/ProfRom.zip";exit 2;fi
X=$(realpath "$1"); R=$(realpath "$2");DIR=$(cd "$(dirname "$0")"&&pwd);WORK=$(mktemp -d "$PWD/mfs-stage2.XXXXXX")
cd "$WORK";unzip -q "$X";unzip -q "$R";cp -r "$DIR/headless" .;patch -p1 < "$DIR/trace.patch"
python3 headless/build.py >build.log 2>&1
python3 - <<'PY'
import struct
with open('global-only.hdi','wb') as f:
 f.write(struct.pack('<8I',0,0,512,128*16*63*512,512,63,16,128))
 f.truncate(512+128*16*63*512)
PY
run(){ SCORP_NEMO=1 headless/xpeccy-headless scorp-keys ProfRomZS256_v4n.rom 0 3000000 "$1.ppm" "$2" 0 "$3" >"$1.log" 2>"$1-ata.log"; }
# Stop after creating global partition. Original experiment included extra navigation, with no further writes.
run global global-only.hdi 'E.~.h,p,E,v,E,v,E,y,E,'
python3 "$DIR/inspect_mfs.py" global-only.hdi --verify global
cp --sparse=always global-only.hdi collection-only.hdi
# Stop immediately after creating local collection.
run collection collection-only.hdi 'E.~.h,p,E,v,E,E,v,E,E,g,a,m,e,s,E,B,B,2,E,'
python3 "$DIR/inspect_mfs.py" collection-only.hdi --verify collection
# Full original local scenario, from the global partition snapshot.
cp --sparse=always global-only.hdi local.hdi
run local local.hdi "$(cat "$DIR/logs/local.keys")"
python3 "$DIR/inspect_mfs.py" local.hdi --verify final
cp --sparse=always local.hdi persisted.hdi
run persist persisted.hdi "$(cat "$DIR/logs/persist.keys")"
cmp local.hdi persisted.hdi
echo "Results $WORK"
