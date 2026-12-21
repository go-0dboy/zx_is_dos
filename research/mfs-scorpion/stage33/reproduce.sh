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
test ! -e cancel && test ! -e local || { echo 'Use a fresh stage33 directory' >&2; exit 1; }
python3 build-scorp.py
for t in cancel local; do
 mkdir "$t"
 cp --reflink=auto --sparse=always ../stage11/boot.hdi "$t/test.hdi"
 rc=0
 (
   cd "$t"
   keys='E.~.h,p,E,v,EvvQv'
   if [[ $t == local ]]; then keys='E.~.h,p,E,v,E.E.Q'; fi
   SC25_MENU=1 SCORP_NEMO=1 ../observer scorp-keys ../../stage25/private/ProfRomZS256_v4n.rom 0 3000000 menu.ppm test.hdi 0 "$keys" >run.log 2>err.log
 ) || rc=$?
 cmp ../stage11/boot.hdi "$t/test.hdi"
 if [[ $t == cancel ]]; then test "$rc" -eq 0; else test "$rc" -eq 86; fi
done
python3 - <<'PY' | tee scorpion.log
import re
from pathlib import Path
for t in ('cancel','local'):
 p=Path(t)
 writes=re.findall(r'^SC25 ATA WRITE (.+)$',(p/'err.log').read_text(),re.M)
 assert writes==['lba=2 count=1 phase=0']*5+(['lba=2 count=1 phase=16'] if t=='local' else []),writes
 trace=(p/'run.log').read_text()
 assert re.search(r'^PARENT phase=1[45] pc=2a22 A=0[01] .* IX=e0c1',trace,re.M)
 assert re.search(r'^CAPTURE step=1[56] key=[EQ] IX=e108',trace,re.M)
 print(f'SCORPION {t} clone_identical=1 startup_writes=5 blocked_lba2={int(t=="local")}')
PY
python3 ../stage24/build-shared.py
python3 ../stage31/extract-transition.py
python3 build-nav.py
python3 build-parent.py
bash build-run.sh
frame=$(mktemp -d ../.lab33-frame.XXXXXX)
menu=$(mktemp -d ../.lab33-menu.XXXXXX)
trap 'rm -rf -- "$frame" "$menu"' EXIT
cp ../stage28/extract-frame.py "$frame/"
cp ../stage29/extract-menu.py "$menu/"
mkdir "$menu/private"
ln -s "$(realpath ../stage31/stock)" "$menu/native"
python3 "$frame/extract-frame.py"
python3 "$menu/extract-menu.py"
cmp "$frame/placement.h" ../stage28/placement.h
cmp "$menu/placement.h" ../stage29/placement.h
for t in plain pattern; do
 stdbuf -o0 ./run "$base" ../stage11/boot.hdi ../stage27/private/glyph-relocated.bin "$menu/private/menu.bin" "$frame/private/rst10-adapter.bin" ../stage27/private/font.bin "$frame/private/frame-relocated.bin" ../stage31/stock/frame.bin "$t" | tee "$t.log"
 grep -q '^PARENT_PASS modals=3 page=0 local_partitions_reads=3 .*ATA_WRITES=0$' "$t.log"
done
test "$(sha256sum ../stage11/boot.hdi | cut -d' ' -f1)" = 826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137
