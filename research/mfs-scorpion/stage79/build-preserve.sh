#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 - <<'PY'
from pathlib import Path
import json
layout=json.loads(Path('slot-layout.json').read_text())
# Only MFS-only regions: standard menu labels and dispatch are normally read.
expr='(off>=0x483f&&off<0x497d)||(off>=0x7d88&&off<0x7d8e)||(off>=0x7d91&&off<0x7d94)||(off>=0x7cad&&off<0x7cb4)||(off>=0xa885&&off<0xa89e)'
syms=json.loads(Path('manager/active-symbols.json').read_text())
Path('regions.h').write_text('/* Generated for SA0, excluding ordinary menu/HDD entry */\nstatic int patched_offset(unsigned off){return '+expr+';}\n'+''.join('#define P_'+k.upper()+' 0x%04x\n'%syms[k] for k in ('boot_go','boot_failure','boot_wait')))
PY
x=manager/Xpeccy-0.6.20260820/src/libxpeccy
mkdir -p private
gcc -std=gnu99 -O1 -DWORDS_LITTLE_ENDIAN -DHAVEZLIB -I"$x" -I"$x/.." -Imanager -c preserve-run.c -o private/preserve-run.o
obj=(); for f in manager/headless/obj/*.o; do [[ $f == */run.c.o ]] || obj+=("$f"); done
gcc -o preserve-run private/preserve-run.o "${obj[@]}" -lm -ldl -lz
