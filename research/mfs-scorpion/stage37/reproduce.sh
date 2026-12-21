#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
cd "$(dirname "$0")"
base=$(realpath ../../../pentagon-nemoide/reference/Pentagon1024zp_CE_MX29F004T.BIN)
rom=$(realpath ../stage11/target.rom)
sha256sum -c <<HASH
96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97  $base
5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93  $rom
HASH
test ! -e results && test ! -e fixtures && test ! -e private
python3 reference-geometries.py >geometries.log
python3 build-image.py
python3 build-harness.py
python3 fixtures.py
image=$(realpath MFS-Pentagon-Lab-37-plan.trd)
mkdir results
pids=()
run(){
 local t=$1 p=$2
 (
 mkdir "results/$t"; cd "results/$t"
 if [[ $p != none ]]; then sha256sum "$p" >before.sha; fi
 stdbuf -o0 ../../boot "$base" "$rom" "$image" "$p" "$t" >run.log 2>&1
 grep -q "^PASS mode=$t .*ATA_WRITE=0 FDC_WRITE=0 ROM_DIFF=0 RAM8_63_DIFF=0" run.log
 if [[ $p != none ]]; then sha256sum -c before.sha >>run.log; fi
 ) & pids+=("$!")
}
for d in fixtures/*.hdi; do run "$(basename "$d" .hdi)" "$(realpath "$d")"; done
for t in valid absent foreign bad-signature bad-root fresh-mfs; do
 case $t in
 valid) p=$(realpath ../stage11/boot.hdi);;
 absent) p=none;;
 fresh-mfs) p=$(realpath ../stage36/ref-980/blank.hdi);;
 *) p=$(realpath ../stage36/fixtures/$t.hdi);;
 esac
 run "$t" "$p"
done
rc=0
for p in "${pids[@]}"; do wait "$p" || rc=1; done
test "$rc" -eq 0
python3 verify-screen.py
grep -hE '^(PLAN|PASS)' results/*/run.log | tee lab37.log
