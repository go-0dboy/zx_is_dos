#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
cd "$(dirname "$0")"
base=$(realpath ../../../pentagon-nemoide/reference/Pentagon1024zp_CE_MX29F004T.BIN)
sha256sum -c <<HASH
307e1099f34a8ad32bb21dc396d03070e7f2b4b67dbb7c9d24b91801992c6d45  ../stage25/private/ProfRomZS256_v4n.rom
826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137  ../stage11/boot.hdi
96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97  $base
e8e7d0883a714514f82ba6b007f71c363b665011ec96f718d582f911b1b0706d  ../stage27/private/glyph-relocated.bin
617a3b8afcb3349d01184bdbc6731de31c1d68280ba2e2c85a259f39d841809c  ../stage27/private/font.bin
HASH
test ! -e reference || { echo 'Use a fresh stage32 directory' >&2; exit 1; }
test -f ../stage31/stock/frame.bin && test -f ../stage31/stock/lines.bin
mkdir reference
python3 build-reference.py
cp --reflink=auto --sparse=always ../stage11/boot.hdi reference/test.hdi
(
  cd reference
  SC25_MENU=1 SCORP_NEMO=1 ../observer scorp-keys ../../stage25/private/ProfRomZS256_v4n.rom 0 3000000 menu.ppm test.hdi 0 'E.~.h,p,E,v,E^vvvv^^^Q' >run.log 2>err.log
)
cmp ../stage11/boot.hdi reference/test.hdi
python3 - <<'PY'
import re
from pathlib import Path
lines=Path("reference/run.log").read_text()
cases=re.findall(r"^CAPTURE step=(\d+) key=(.) IX=([0-9a-f]{4}) row=(\d+)$",lines,re.M)
want=[(str(13+i),k,'e0c1' if k!='Q' else 'e108',str(row)) for i,(k,row) in enumerate(zip('E^vvvv^^^Q',[0,0,1,2,3,0,3,2,1,0]))]
assert cases==want,cases
writes=re.findall(r"^SC25 ATA WRITE (.+)$",Path("reference/err.log").read_text(),re.M)
assert writes==["lba=2 count=1 phase=0"]*5,writes
print("REFERENCE_PASS menu movements=7; post-startup ATA writes=0; disk clone identical")
PY
frame=$(mktemp -d ../.lab32-frame.XXXXXX)
menu=$(mktemp -d ../.lab32-menu.XXXXXX)
trap 'rm -rf -- "$frame" "$menu"' EXIT
cp ../stage28/extract-frame.py "$frame/"
cp ../stage29/extract-menu.py "$menu/"
mkdir "$menu/private"
ln -s "$(realpath ../stage31/stock)" "$menu/native"
python3 "$frame/extract-frame.py"
python3 "$menu/extract-menu.py"
cmp "$frame/placement.h" ../stage28/placement.h
cmp "$menu/placement.h" ../stage29/placement.h
python3 ../stage31/extract-transition.py
python3 ../stage31/build-replay.py
python3 build-nav.py
python3 build-replay.py
stdbuf -o0 ./replay ../stage31/stock/lines.bin ../stage27/private/glyph-relocated.bin "$menu/private/menu.bin" "$frame/private/rst10-adapter.bin" ../stage27/private/font.bin "$base" ../stage31/stock/frame.bin "$frame/private/frame-relocated.bin" | tee lab32.log
grep -q '^NAV_PASS transitions=7 .* exit=1 held_repeat=0 disk_io=0$' lab32.log
