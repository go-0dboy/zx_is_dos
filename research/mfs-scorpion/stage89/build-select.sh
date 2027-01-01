#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
m=../stage80/manager
x=$m/Xpeccy-0.6.20260820/src/libxpeccy
gcc -std=gnu99 -O1 -DWORDS_LITTLE_ENDIAN -DHAVEZLIB -I"$x" -I"$x/.." -I../stage85/manager -c select-run.c -o select-run.o
obj=(); for f in "$m"/headless/obj/*.o; do [[ $f == */run.c.o ]] || obj+=("$f"); done
gcc -o select-run select-run.o "${obj[@]}" -lm -ldl -lz
