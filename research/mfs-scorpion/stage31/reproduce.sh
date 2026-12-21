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
test ! -e stock && test ! -e pattern || { echo 'Use a fresh stage31 directory' >&2; exit 1; }
python3 build-reference.py
for t in stock pattern; do
  mkdir "$t"
  cp --reflink=auto --sparse=always ../stage11/boot.hdi "$t/test.hdi"
  (
    cd "$t"
    unset LAB31_PATTERN
    if [[ $t == pattern ]]; then export LAB31_PATTERN=1; fi
    SC25_MENU=1 SCORP_NEMO=1 ../reference scorp-keys ../../stage25/private/ProfRomZS256_v4n.rom 0 3000000 menu.ppm test.hdi 0 'E.~.h,p,E,v,E' >run.log 2>err.log
  )
  cmp ../stage11/boot.hdi "$t/test.hdi"
  grep -qx 'LINE_CAPTURE count=5' "$t/run.log"
done
frame=$(mktemp -d ../.lab31-frame.XXXXXX)
menu=$(mktemp -d ../.lab31-menu.XXXXXX)
trap 'rm -rf -- "$frame" "$menu"' EXIT
cp ../stage28/extract-frame.py "$frame/"
cp ../stage29/extract-menu.py "$menu/"
mkdir "$menu/private"
ln -s "$(realpath stock)" "$menu/native"
python3 "$frame/extract-frame.py"
python3 "$menu/extract-menu.py"
cmp "$frame/placement.h" ../stage28/placement.h
cmp "$menu/placement.h" ../stage29/placement.h
python3 extract-transition.py
python3 build-replay.py
run(){
  local t=$1; shift
  stdbuf -o0 ./replay "$t/lines.bin" ../stage27/private/glyph-relocated.bin "$menu/private/menu.bin" "$frame/private/rst10-adapter.bin" ../stage27/private/font.bin "$base" "$t/frame.bin" "$frame/private/frame-relocated.bin" "$@"
}
for t in stock pattern; do
  run "$t" | tee "$t.replay.log"
  grep -q '^MENU_PASS ' "$t.replay.log"
done
grep -q 'pixel_slots=448 nonzero_before=0 attribute_slots=56' stock.replay.log
grep -q 'pixel_slots=448 nonzero_before=448 attribute_slots=56' pattern.replay.log
rc=0
run pattern skip-pixel > negative.replay.log || rc=$?
cat negative.replay.log
test "$rc" -eq 77
grep -q 'screen_diff=446 pixel_slots=448 nonzero_before=448 attribute_slots=56' negative.replay.log
