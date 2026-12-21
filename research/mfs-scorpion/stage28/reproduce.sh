#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
test ! -e native || { echo "Use fresh native directory"; exit 1; }
sha256sum -c <<'HASH'
307e1099f34a8ad32bb21dc396d03070e7f2b4b67dbb7c9d24b91801992c6d45  ../stage25/private/ProfRomZS256_v4n.rom
96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97  ../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN
826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137  ../stage11/boot.hdi
e8e7d0883a714514f82ba6b007f71c363b665011ec96f718d582f911b1b0706d  ../stage27/private/glyph-relocated.bin
617a3b8afcb3349d01184bdbc6731de31c1d68280ba2e2c85a259f39d841809c  ../stage27/private/font.bin
HASH
python build-capture.py
mkdir native
cp --reflink=auto --sparse=always ../stage11/boot.hdi native/temp.hdi
(
 cd native
 SC25_MENU=1 SCORP_NEMO=1 ../capture scorp-keys ../../stage25/private/ProfRomZS256_v4n.rom 0 3000000 menu.ppm temp.hdi 0 'E.~.h,p,E,v,E' >run.log 2>err.log
)
cmp ../stage11/boot.hdi native/temp.hdi
python extract-frame.py
python build-replay.py
./replay native/frame.bin ../stage27/private/glyph-relocated.bin private/frame-relocated.bin private/rst10-adapter.bin ../stage27/private/font.bin ../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN >replay.log 2>&1
cat replay.log
