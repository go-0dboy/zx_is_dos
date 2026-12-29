#!/bin/bash
set -eu
cd "$(dirname "$0")"
m=unified-manager
[[ -d "$m" ]] || m=../stage53/manager
python3 - "$m" <<'PY'
import sys
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from assembler import assemble
Path('probe.bin').write_bytes(assemble(Path('probe.asm').read_text(),0x8000)[0])
PY
x=$m/Xpeccy-0.6.20260820/src/libxpeccy
obj=()
for f in "$m"/headless/obj/*.o; do [[ $f == */run.c.o ]] || obj+=("$f"); done
gcc -std=gnu99 -O1 -DWORDS_LITTLE_ENDIAN -DHAVEZLIB -I"$x" -I"$x/.." -I"$m" probe.c "${obj[@]}" -lm -ldl -lz -o probe
