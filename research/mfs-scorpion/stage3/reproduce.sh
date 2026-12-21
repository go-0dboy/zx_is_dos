#!/usr/bin/env bash
# Place this Lab03 directory next to "stage2" containing the built Lab02.
set -euo pipefail
cd "$(dirname "$0")"
ref=../stage2/result2/images/local.hdi
rom=../stage2/ProfRomZS256_v4n.rom
python3 build-test.py
python3 generate-probes.py
out=$(mktemp -d "$PWD/repro.XXXXXX")
for case in baseline cmos2 rw; do
    cp --sparse=always "$ref" "$out/$case.hdi"
    if [[ "$case" == baseline ]]; then unset MFS_CMOS; n=3000000; else export MFS_CMOS=1; n=12000000; fi
    if [[ "$case" == rw ]]; then probe=rw; else probe=read; fi
    SCORP_NEMO=1 MFS_TEST_CODE="$PWD/probes/$probe.bin" ./test-headless scorp-keys "$rom" 0 "$n" "$out/$case.ppm" "$out/$case.hdi" 0 'E.X' >"$out/$case.log" 2>"$out/$case.ata"
done
python3 verify.py "$out" "$ref"
printf 'Results: %s\n' "$out"
