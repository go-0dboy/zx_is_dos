#!/usr/bin/env python3
"""Restore selected objects to their original directory layout without modifying raw files."""
import argparse, hashlib, json, pathlib, re
p=argparse.ArgumentParser();p.add_argument('catalog',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);p.add_argument('--origin',default='',help='Substring of original disk/archive name');a=p.parse_args()
m=json.loads((a.catalog/'manifest.json').read_text(encoding='utf-8'));count=0
for r in m['records']:
    if a.origin.casefold() not in r['origin'].casefold():continue
    origin=r['origin'];key=hashlib.sha256(origin.encode()).hexdigest()[:12]
    label=re.sub(r'[^\w.+-]','_',origin.split('::')[-1])[:80]
    parts=r['path'].split('/');parts=[re.sub(r'[<>:"\\|?*\x00-\x1f]','_',x) for x in parts]
    if any(x in ('','.','..') for x in parts):raise ValueError(r['path'])
    dest=a.output/(label+'__'+key)/pathlib.Path(*parts)
    data=(a.catalog/r['stored']).read_bytes()
    if dest.exists() and dest.read_bytes()!=data:dest=dest.with_name(dest.stem+'__'+r['sha256'][:12]+dest.suffix)
    dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data);count+=1
print('Restored',count,'record occurrences')
