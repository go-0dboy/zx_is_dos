#!/bin/bash
set -eu
cd "$(dirname "$0")"
python3 gen-observer.py
x=manager/Xpeccy-0.6.20260820/src/libxpeccy
# First execute make harness in manager.
obj=()
for f in manager/headless/obj/*.o; do [[ $f == */run.c.o ]] || obj+=("$f"); done
gcc -std=gnu99 -O1 -DWORDS_LITTLE_ENDIAN -DHAVEZLIB -I"$x" -I"$x/.." reference.c "${obj[@]}" -lm -ldl -lz -o reference
