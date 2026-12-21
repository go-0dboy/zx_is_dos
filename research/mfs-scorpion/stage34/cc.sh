#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
x=../stage4/Xpeccy-0.6.20260820/src/libxpeccy
gcc -std=gnu99 -O1 -DWORDS_LITTLE_ENDIAN -DHAVEZLIB -I"$x" -I"$x/.." -c "$1.c" -o "$1.o"
obj=()
for f in ../stage4/headless/obj/*.o; do [[ $f == */run.c.o ]] || obj+=("$f"); done
gcc -o "$1" "$1.o" "${obj[@]}" -lm -ldl -lz
