#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 4 ]]; then echo "usage: $0 Xpeccy.zip ROM.bin Lab02-local.hdi Lab03-rw.hdi" >&2; exit 2; fi
x=$(realpath "$1"); rom=$(realpath "$2"); local=$(realpath "$3"); rw=$(realpath "$4")
for f in "$x" "$rom" "$local" "$rw"; do [[ -f "$f" ]] || exit 2; done
cd "$(dirname "$(realpath "$0")")"
printf '%s  %s\n' 549658d42814684c9fb5c23afbe89df6b16816aa9d92213088e43fcf91993583 "$x" | sha256sum -c
[[ ! -e Xpeccy-0.6.20260820 && ! -e experimental.rom ]] || { echo "Existing source or experimental ROM; use fresh extraction" >&2; exit 2; }
unzip -q "$x"
cp model/crocodile.c Xpeccy-0.6.20260820/src/libxpeccy/hardware/
patch -d Xpeccy-0.6.20260820 -p1 < model/register.patch
patch -d Xpeccy-0.6.20260820 -p1 < model/hdd-raw.patch
python3 headless/build.py --clean
python3 assemble-probe.py
printf '%s  %s\n' e0678690463a17b618803c26e79d3b43ff4518c04d07db158c5ba42af3c0014a probe.bin | sha256sum -c
python3 test_lab5.py "$rom" "$local" "$rw" | tee suite.log
