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
python3 build-harness.py
if [[ ! -e ref-980/blank.hdi ]]; then python3 ref-init.py | tee ref-init.log; fi
python3 verify-reference.py >reference-check.log
test ! -e fixtures && test ! -e results || { echo 'Use a fresh fixtures and results directory' >&2; exit 1; }
python3 fixtures.py
mkdir results
pids=()
cases=(valid absent blank foreign bad-signature bad-root fresh-mfs)
for t in "${cases[@]}"; do (
 mkdir -p "results/$t"; cd "results/$t"
 d=../../fixtures/$t.hdi
 if [[ $t == valid ]]; then d=../../../stage11/boot.hdi
 elif [[ $t == absent ]]; then d=none
 elif [[ $t == fresh-mfs ]]; then d=../../ref-980/blank.hdi; fi
 if [[ $d != none ]]; then sha256sum "$d" >input.sha256; fi
 stdbuf -o0 ../../boot "$base" ../../../stage11/target.rom ../../MFS-Pentagon-Lab-36-diag.trd "$d" "$t" >run.log 2>&1
 grep -q "^PASS mode=$t .*ATA_WRITE=0 FDC_WRITE=0 ROM_DIFF=0 RAM8_63_DIFF=0" run.log
 if [[ $d != none ]]; then sha256sum -c input.sha256 >>run.log; fi
) & pids+=("$!"); done
rc=0
for p in "${pids[@]}"; do wait "$p" || rc=1; done
for t in "${cases[@]}"; do tail -10 "results/$t/run.log"; done
exit "$rc"
