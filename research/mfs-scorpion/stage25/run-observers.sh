#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# Original ROM from user archive, not redistributed.
test -f private/ProfRomZS256_v4n.rom
for d in scorp-test fat-test; do [[ ! -e "$d" ]] || { echo "Use fresh directories: $d" >&2; exit 1; }; done
mkdir scorp-test fat-test
cp --sparse=always ../stage11/boot.hdi scorp-test/temp.hdi
sha256sum ../stage11/boot.hdi ../stage11/target.rom private/ProfRomZS256_v4n.rom >inputs-before.sha256
(
 cd scorp-test
 SC25_MENU=1 SCORP_NEMO=1 ../scorp-observer scorp-keys ../private/ProfRomZS256_v4n.rom 0 3000000 menu.ppm temp.hdi 0 'E.~.h,p,E,v,E' >run.log 2>err.log
)
(
 cd fat-test
 BASE_ROM="$(realpath ../../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN)" EXPECTED_KERNEL="$(realpath ../../stage8/images/saved-kernel.bin)" MGR_PAYLOAD="$(realpath ../../stage21/browser.bin)" SCANNER_PAYLOAD="$(realpath ../../stage21/scanner.bin)" GUARD=1 ../fat-observer "$(realpath ../../stage11/target.rom)" 15 0 "$(realpath ../../stage11/boot.hdi)" e >run.log 2>&1
)
sha256sum -c inputs-before.sha256
python3 analyze.py
