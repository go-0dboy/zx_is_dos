#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 - <<'PY'
from pathlib import Path
import json
patches=json.loads(Path('native-layout.json').read_text())['patches']
expr='(off>=0x483f&&off<0x49be)||(off>=0x7d88&&off<0x7d8e)||'+'||'.join('(off>=0x%x&&off<0x%x)'%(p['offset'],p['offset']+p['length']) for p in patches if p['kind']!='menu label')
Path('regions.h').write_text('/* Generated from native-layout.json */\nstatic int patched_offset(unsigned off){return '+expr+';}\n')
PY
x=manager/Xpeccy-0.6.20260820/src/libxpeccy
mkdir -p private
gcc -std=gnu99 -O1 -DWORDS_LITTLE_ENDIAN -DHAVEZLIB -I"$x" -I"$x/.." -Imanager -c preserve-run.c -o private/preserve-run.o
obj=(); for f in manager/headless/obj/*.o; do [[ $f == */run.c.o ]] || obj+=("$f"); done
gcc -o preserve-run private/preserve-run.o "${obj[@]}" -lm -ldl -lz
