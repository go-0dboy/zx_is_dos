#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
x=Xpeccy-0.6.20260820/src/libxpeccy
# Xpeccy upstream omits ATA IDENTIFY words 60–61. Populate from existing HDI geometry,
# as used in prior labs; no changes to guest ATA driver or transfer contents.
python3 - "$x/hdd.c" <<'PY'
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text()
needle='dev->buf.data[99] = (dev->hasDMA'
patch='for (int i=0;i<4;i++) dev->buf.data[120+i]=(dev->maxlba>>(8*i))&255;'
if patch not in s:
 i=s.index(needle);i=s.index('\n',i)
 s=s[:i]+'\n\t\t\t\t'+patch+' // LBA28 capacity words 60-61'+s[i:];p.write_text(s)
PY
python3 headless/build.py
python3 build-ui-test.py
obj=()
for f in headless/obj/*.o; do [[ $f == */run.c.o ]] || obj+=("$f"); done
for name in gap-run ui-run copy-run codec-run preserve-run disasm; do
 gcc -std=gnu99 -O1 -DWORDS_LITTLE_ENDIAN -DHAVEZLIB -I"$x" -I"$x/.." -c "$name.c" -o "$name.o"
 gcc -o "$name" "$name.o" "${obj[@]}" -lm -ldl -lz
done
