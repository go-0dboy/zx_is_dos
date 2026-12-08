#!/usr/bin/env python3
"""Verify and import the known archival snapshot; never execute archived programs."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import zipfile

SHA256 = "85344d94ca9422867e61aaedbf08ca0f64bc9ddd49744894ab0816ad326fe39b"
COUNT = 2557
OBJECTS = 2549

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args()
    root = args.root.resolve()
    if hashlib.sha256(args.archive.read_bytes()).hexdigest() != SHA256:
        raise SystemExit("Unexpected archive SHA-256")
    with zipfile.ZipFile(args.archive) as z:
        names = z.namelist()
        if len(names) != COUNT or len(set(names)) != COUNT or z.testzip() is not None:
            raise SystemExit("Archive inventory or CRC mismatch")
        manifest = json.loads(z.read("catalog/manifest.json"))
        objects = {}
        for record in manifest["records"]:
            name = "catalog/" + record["stored"]
            expected = (record["size"], record["sha256"])
            if name in objects and objects[name] != expected:
                raise SystemExit("Conflicting manifest: " + name)
            objects[name] = expected
        if len(objects) != OBJECTS or set(objects) != {n for n in names if n.startswith("catalog/") and n != "catalog/manifest.json"}:
            raise SystemExit("Unexpected catalog inventory")
        for name, (size, digest) in objects.items():
            raw = z.read(name)
            if len(raw) != size or hashlib.sha256(raw).hexdigest() != digest:
                raise SystemExit("Object mismatch: " + name)
        # Preflight all destinations before writing anything.
        for name in names:
            p = PurePosixPath(name)
            if p.is_absolute() or ".." in p.parts or not p.parts or p.parts[0] == ".git":
                raise SystemExit("Unsafe archive entry: " + name)
            dest = root.joinpath(*p.parts)
            if not dest.resolve().is_relative_to(root):
                raise SystemExit("Destination escapes root: " + name)
            if dest.exists() and dest.read_bytes() != z.read(name):
                # The archive's original README has deliberately different wording.
                if name != "README.md":
                    raise SystemExit("Existing file differs: " + name)
        for name in names:
            dest = root.joinpath(*PurePosixPath(name).parts)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(z.read(name))
        for name in names:
            if root.joinpath(*PurePosixPath(name).parts).read_bytes() != z.read(name):
                raise SystemExit("Imported bytes differ: " + name)
    print(f"Imported {COUNT} exact files, verified {OBJECTS} catalog objects")

if __name__ == "__main__":
    main()
