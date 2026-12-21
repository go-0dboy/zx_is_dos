#!/usr/bin/env python3
"""Verify and unpack the original lab archives into a NEW destination."""
import hashlib
import json
import sys
import zipfile
from pathlib import Path, PurePosixPath

root = Path(__file__).resolve().parent
manifest = json.loads((root / 'manifest.json').read_text())
if len(sys.argv) != 2:
    raise SystemExit('Usage: python3 materialize_labs.py /path/to/new/mfs-lab')
dest = Path(sys.argv[1]).expanduser()
if dest.exists() or dest.is_symlink():
    raise SystemExit(f'Destination already exists: {dest}')
# Validate all archives before making any output.
for item in manifest['stages']:
    p = root / item['archive']
    if p.stat().st_size != item['size_bytes'] or hashlib.sha256(p.read_bytes()).hexdigest() != item['sha256']:
        raise SystemExit(f'Invalid archive: {p}')
dest.mkdir(parents=True)
for item in manifest['stages']:
    stage = f"stage{item['stage']}"
    target = dest / stage
    target.mkdir()
    with zipfile.ZipFile(root / item['archive']) as z:
        for entry in z.infolist():
            name = PurePosixPath(entry.filename)
            if name.is_absolute() or '..' in name.parts or '\\' in entry.filename:
                raise ValueError(f'Unsafe path: {entry.filename}')
            parts = name.parts
            if parts and parts[0] == stage:
                parts = parts[1:]
            if not parts:
                continue
            p = target.joinpath(*parts)
            if entry.is_dir():
                p.mkdir(parents=True, exist_ok=True)
                continue
            p.parent.mkdir(parents=True, exist_ok=True)
            with z.open(entry) as source, p.open('xb') as out:
                while data := source.read(1024 * 1024):
                    out.write(data)
    print(stage, 'OK')
