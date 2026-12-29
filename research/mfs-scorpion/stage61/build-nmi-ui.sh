#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
x=manager/Xpeccy-0.6.20260820/src/libxpeccy
mkdir -p private
gcc -std=gnu99 -O1 -DWORDS_LITTLE_ENDIAN -DHAVEZLIB -I"$x" -I"$x/.." -Imanager -c nmi-ui-run.c -o private/nmi-ui-run.o
obj=(); for f in manager/headless/obj/*.o; do [[ $f == */run.c.o ]] || obj+=("$f"); done
gcc -o nmi-ui-run private/nmi-ui-run.o "${obj[@]}" -lm -ldl -lz
