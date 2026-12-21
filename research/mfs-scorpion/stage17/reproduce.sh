#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
ORIG=../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN
KEYS='dddddddddddde.zs .'
FMT='!D!vvv!vvvvv!04096!vvvv!v!'
CMD='A:SERVICE\create.com'
BASE=../stage16/native/isdos.hdi
# Ensure fresh destinations, including the generated installer.
for f in aligned.hdi dual.DSK dual-profile.blk format-test2.hdi file-test.hdi readback-test.hdi interrupted.hdi interrupted-cat.hdi recovered-format.hdi; do [[ ! -e "$f" && ! -L "$f" ]] || { echo "Existing $f"; exit 1; }; done
printf '%s  %s\n' 5c71350c6c48673b2422fd7c1c3abeaa6e1e0328d2a752562a3265f7209dd87a "$BASE" | sha256sum -c
python3 assemble-probe.py
python3 build-run.py
cp --sparse=always "$BASE" aligned.hdi
LAB16_WRITE=YES ./copy-run "$ORIG" ../stage11/target.rom aligned.hdi probe.bin 3 0 1024 fmt17 1 32 >aligned.log
python3 ../stage8/src/configure_profile.py aligned.hdi ../stage8/images/ide+6-bounds.blk ../stage8/src/bounds-symbols.json dual-profile.blk 2:1 3:5
python3 prepare-dual.py
python3 build-format.py
python3 build-shell.py
cp --sparse=always aligned.hdi format-test2.hdi
LAB17_WRITE=YES LAB17_KEYS="$FMT"'Y.....' ./format-run "$ORIG" unused dual.DSK format-test2.hdi "$KEYS" "$CMD" >interactive2.log 2>&1
cp --sparse=always format-test2.hdi file-test.hdi
LAB17_WRITE=YES ./shell-run "$ORIG" unused dual.DSK file-test.hdi "$KEYS" 'CAT D:|A:SHELL\copy.com A:readme.txt D:|CAT D:' >file-test.log 2>&1
cp --sparse=always file-test.hdi readback-test.hdi
LAB17_WRITE=YES ./shell-run "$ORIG" unused dual.DSK readback-test.hdi "$KEYS" 'CAT D:|A:SHELL\copy.com D:readme.txt D:verify.txt|CAT D:' >readback-test.log 2>&1
cp --sparse=always aligned.hdi interrupted.hdi
set +e
LAB17_WRITE=YES LAB17_STOP_BEFORE_WRITE=14 LAB17_KEYS="$FMT"'Y.....' ./format-run "$ORIG" unused dual.DSK interrupted.hdi "$KEYS" "$CMD" >interrupted.log 2>&1
rc=$?;printf 'exit=%s\n' "$rc" >>interrupted.log
set -e
[[ "$rc" == 94 ]]
cp --sparse=always interrupted.hdi interrupted-cat.hdi
./shell-run "$ORIG" unused dual.DSK interrupted-cat.hdi "$KEYS" 'CAT D:' >interrupted-cat.log 2>&1
cp --sparse=always interrupted.hdi recovered-format.hdi
LAB17_WRITE=YES LAB17_KEYS="$FMT"'YYES!<<YES!Y.....' ./format-run "$ORIG" unused dual.DSK recovered-format.hdi "$KEYS" "$CMD" >recover-format.log 2>&1
cmp format-test2.hdi recovered-format.hdi
cmp interrupted.hdi interrupted-cat.hdi
r="$PWD"; mkdir -p cold-boot
(cd cold-boot; BASE_ROM="$r/../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN" EXPECTED_KERNEL="$r/../stage8/images/saved-kernel.bin" MGR_PAYLOAD="$r/../stage12/probe.bin" GUARD=1 VERIFY=1 "$r/../stage12/menu-run" "$r/../stage11/target.rom" 15 0 "$r/readback-test.hdi" dde >run.log 2>&1)
python3 verify_lab17.py
python3 align-tests.py
python3 verify-recovery.py
