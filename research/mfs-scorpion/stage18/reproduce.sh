#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
ORIG=../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN
BASE=../stage17/readback-test.hdi
KEYS='dddddddddddde.zs .'
FMT='!D!@vvv!vvvvv!04096!vvvv!v!@@@'
CMD='A:SERVICE\create.com'
# In a fresh stage18 directory only; never overwrite existing HDIs.
for f in *.hdi original.blk normal.DSK maint.DSK; do [[ ! -e "$f" && ! -L "$f" ]] || { echo "Existing $f"; exit 1; }; done
printf '%s  %s\n' fbceb316a4a8dcbf4e84e4cb1bff7e465d9488083bdb3410d05c5a01a611b4cc "$BASE" | sha256sum -c
python3 extract-driver.py
python3 build-driver.py
python3 prepare-dsk.py mfs-lba.blk normal.DSK
python3 prepare-dsk.py mfs-lba-maint.blk maint.DSK
for p in test format trace shell boot-install manager manager-run; do python3 "build-$p.py"; done
clone(){ cp --sparse=always --no-clobber "$1" "$2"; }
clone "$BASE" normal-final.hdi
clone "$BASE" unaligned-ready.hdi
clone "$BASE" maintenance-native.hdi
clone ../stage17/interrupted.hdi interrupted-normal.hdi
clone "$BASE" bad-crc.hdi
clone "$BASE" bad-overlap.hdi
python3 - <<'PY'
with open('unaligned-ready.hdi','r+b') as f:
 f.seek((40960+1)*512);p=f.read(1048576);f.seek((38408+1)*512);f.write(p)
with open('bad-crc.hdi','r+b') as f:f.seek(1544);f.write(b'\x01')
with open('bad-overlap.hdi','r+b') as f:f.seek(16977);f.write(b'\x08\x96')
PY
for spec in 'normal-final mfs-lba 0' 'unaligned-ready mfs-lba 1' 'interrupted-normal mfs-lba 2' 'maintenance-native mfs-lba-maint 3' 'bad-crc mfs-lba 4' 'bad-overlap mfs-lba 4'; do
 read -r f drv mode <<<"$spec"
 log="$f.log"; [[ "$f" != unaligned-ready ]] || log=unaligned-native.log
 [[ "$f" != interrupted-normal ]] || log=interrupted-native.log
 LAB18_TEST=YES ./driver-test "$drv.blk" "$f.hdi" "$ORIG" "$mode" >"$log" 2>&1
done
clone "$BASE" kernel-normal.hdi
./shell-run "$ORIG" unused normal.DSK kernel-normal.hdi "$KEYS" 'CAT C:BOOT|CAT D:' >kernel-normal.log 2>&1
clone "$BASE" unaligned-format.hdi
LAB18_WRITE=YES LAB18_KEYS="$FMT" ./format-run "$ORIG" unused maint.DSK unaligned-format.hdi "$KEYS" "$CMD" >unaligned-format.log 2>&1
clone "$BASE" trace-format.hdi
LAB18_WRITE=YES LAB18_KEYS="$FMT" ./format-trace "$ORIG" unused maint.DSK trace-format.hdi "$KEYS" "$CMD" >trace-format.log 2>&1
clone unaligned-format.hdi actual-file.hdi
LAB18_WRITE=YES ./shell-run "$ORIG" unused normal.DSK actual-file.hdi "$KEYS" 'CAT C:BOOT|CAT D:|CAT E:|A:SHELL\copy.com A:readme.txt D:|CAT D:' >actual-file.log 2>&1
clone actual-file.hdi actual-readback.hdi
LAB18_WRITE=YES ./shell-run "$ORIG" unused normal.DSK actual-readback.hdi "$KEYS" 'CAT D:|A:SHELL\copy.com D:readme.txt D:verify.txt|CAT D:' >actual-readback.log 2>&1
clone unaligned-ready.hdi seeded-copy.hdi
LAB18_WRITE=YES ./shell-run "$ORIG" unused normal.DSK seeded-copy.hdi "$KEYS" 'CAT C:BOOT|CAT D:|CAT E:|A:SHELL\copy.com A:readme.txt D:new.txt|CAT D:' >seeded-copy.log 2>&1
for f in actual-readback interrupted-normal bad-crc bad-overlap; do LAB18_WRITE=YES ./manager-run "$ORIG" ../stage11/target.rom "$f.hdi" manager.bin 0 0 0 none 0 >"api-$f.log" 2>&1; done
for f in boot-install boot-install-trace; do
 clone actual-readback.hdi "$f.hdi"
 LAB18_WRITE=YES ./boot-install-run "$ORIG" unused normal.DSK "$f.hdi" "$KEYS" 'L_S /C|L_Q /C|L_T /C|CAT C:BOOT|C:BOOT\sv.com is|C:BOOT\uni_con.com' >"$f.log" 2>&1
done
r="$PWD"; mkdir -p cold-boot
(cd cold-boot; BASE_ROM="$r/$ORIG" EXPECTED_KERNEL="$r/../stage8/images/saved-kernel.bin" MGR_PAYLOAD="$r/../stage12/probe.bin" GUARD=1 VERIFY=1 "$r/../stage12/menu-run" "$r/../stage11/target.rom" 15 0 "$r/actual-readback.hdi" dde >run.log 2>&1)
python3 verify_lab18.py >verify_lab18.log
