#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
test ! -e native || { echo 'Use a fresh stage30/native' >&2; exit 1; }
sha256sum -c <<'HASH'
307e1099f34a8ad32bb21dc396d03070e7f2b4b67dbb7c9d24b91801992c6d45  ../stage25/private/ProfRomZS256_v4n.rom
826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137  ../stage11/boot.hdi
HASH
python3 build-gap.py
mkdir native
cp --reflink=auto --sparse=always ../stage11/boot.hdi native/temp.hdi
(
 cd native
 SC25_MENU=1 SCORP_NEMO=1 ../gap scorp-keys ../../stage25/private/ProfRomZS256_v4n.rom 0 3000000 menu.ppm temp.hdi 0 'E.~.h,p,E,v,E' > run.log 2> err.log
)
cmp ../stage11/boot.hdi native/temp.hdi
python3 verify-gap.py native/run.log native/err.log
