#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
cd "$(dirname "$0")"
base=$(realpath ../../../pentagon-nemoide/reference/Pentagon1024zp_CE_MX29F004T.BIN)
sha256sum -c <<HASH
96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97  $base
5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93  ../stage11/target.rom
826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137  ../stage11/boot.hdi
HASH
python3 ../stage24/build-shared.py
python3 ../stage31/extract-transition.py
python3 ../stage33/build-nav.py
python3 ../stage33/build-parent.py
python3 extract-font.py
python3 budget.py >budget.log
bash cc.sh stock
./stock "$base" ../stage11/target.rom de | tee stock.log
grep -q 'STOCK menu PC=3685 SP=5bfb P7=07' stock.log
python3 build-footprint.py
frame=$(mktemp -d ../.lab34-frame.XXXXXX)
menu=$(mktemp -d ../.lab34-menu.XXXXXX)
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
 (cd ../stage33; stdbuf -o0 ../stage34/integrated "$base" ../stage11/boot.hdi ../stage27/private/glyph-relocated.bin "$menu/private/menu.bin" "$frame/private/rst10-adapter.bin" ../stage27/private/font.bin "$frame/private/frame-relocated.bin" ../stage31/stock/frame.bin "$t") | tee "footprint-$t.log"
 grep -q '^FONT_Z80_PASS decoded=2048 stored_stream=1040 decoder=68$' "footprint-$t.log"
 grep -q '^FOOTPRINT_PASS untouched=61 D_bank8_diff=0 ROM_diff=0 ' "footprint-$t.log"
 grep -q '^PARENT_PASS modals=3 .*ATA_WRITES=0$' "footprint-$t.log"
done
test "$(sha256sum ../stage11/boot.hdi | cut -d' ' -f1)" = 826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137
