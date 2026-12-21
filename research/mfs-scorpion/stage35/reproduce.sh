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
python3 build-image.py
bash build-harness.sh
sha256sum -c <<'HASH'
f62d35e049fc1dea1577211db7de4a258780ab284f7d2338ac0bfde3569a919e  MFS-Pentagon-Lab-35.trd
HASH
test ! -e results || { echo 'Use a fresh results directory' >&2; exit 1; }
for t in valid absent; do
 mkdir -p "results/$t"
 (
   cd "results/$t"
   disk=none
   if [[ $t == valid ]]; then disk=../../../stage11/boot.hdi; fi
   stdbuf -o0 ../../boot "$base" ../../../stage11/target.rom ../../MFS-Pentagon-Lab-35.trd "$disk" "$t" | tee run.log
   grep -q '^BOOT TRD sectors_read_commands=30 copied_segments=16 bytes=6349' run.log
   grep -q "^PASS mode=$t .*ATA_WRITE=0 FDC_WRITE=0 ROM_DIFF=0 RAM8_63_DIFF=0 D_CANARIES=2 native_menu=1$" run.log
 )
done
sha256sum -c <<HASH
96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97  $base
5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93  ../stage11/target.rom
826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137  ../stage11/boot.hdi
f62d35e049fc1dea1577211db7de4a258780ab284f7d2338ac0bfde3569a919e  MFS-Pentagon-Lab-35.trd
HASH
