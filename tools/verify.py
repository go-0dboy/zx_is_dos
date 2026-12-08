#!/usr/bin/env python3
"""Verify all locally stored original objects against the extraction manifest."""
import collections, hashlib, json, pathlib, sys
root=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'catalog')
meta=json.loads((root/'manifest.json').read_text(encoding='utf-8'))
seen={}
for rec in meta['records']:
    path=root/rec['stored']
    if path in seen:
        assert seen[path]==(rec['size'],rec['sha256']),path
        continue
    raw=path.read_bytes()
    assert len(raw)==rec['size'],path
    assert hashlib.sha256(raw).hexdigest()==rec['sha256'],path
    seen[path]=(rec['size'],rec['sha256'])
print('Verified',len(seen),'unique stored objects;',len(meta['records']),'references')
print(collections.Counter(p.relative_to(root).parts[0] for p in seen))
