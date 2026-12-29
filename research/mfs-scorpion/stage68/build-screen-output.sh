#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
x=manager/Xpeccy-0.6.20260820/src/libxpeccy
mkdir -p private
gcc -std=gnu99 -O1 -DWORDS_LITTLE_ENDIAN -DHAVEZLIB -I"$x" -I"$x/.." -Imanager -c screen-output-run.c -o private/screen-output-run.o
obj=(); for f in manager/headless/obj/*.o; do [[ $f == */run.c.o ]] || obj+=("$f"); done
gcc -o screen-output-run private/screen-output-run.o "${obj[@]}" -lm -ldl -lz
