#!/usr/bin/env python3
"""Reassemble the exact original/converted ZIPs and verify every SHA-256."""
from pathlib import Path
import hashlib, json, tempfile, os

ROOT = Path(__file__).resolve().parent
for record in json.loads((ROOT / "ARCHIVES.json").read_text(encoding="utf-8")):
    dest = ROOT / record["path"]
    if dest.exists():
        data = dest.read_bytes()
        if len(data) != record["size"] or hashlib.sha256(data).hexdigest() != record["sha256"]:
            raise SystemExit(f"Refusing to overwrite mismatching archive: {dest}")
        print(f"Already verified: {dest}")
        continue
    with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as out:
        temporary = Path(out.name)
        try:
            total = hashlib.sha256()
            count = 0
            for part in record["parts"]:
                data = (ROOT / part["path"]).read_bytes()
                if len(data) != part["size"] or hashlib.sha256(data).hexdigest() != part["sha256"]:
                    raise ValueError(f"Invalid archive part: {part['path']}")
                out.write(data)
                total.update(data)
                count += len(data)
            if count != record["size"] or total.hexdigest() != record["sha256"]:
                raise ValueError(f"Invalid reconstructed archive: {dest}")
            out.close()
            os.replace(temporary, dest)
        except BaseException:
            temporary.unlink(missing_ok=True)
            raise
    print(f"Restored and verified: {dest}")
