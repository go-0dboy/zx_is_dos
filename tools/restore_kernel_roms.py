#!/usr/bin/env python3
"""Recover original ROM bytes omitted by the first catalog; verify against manifest."""
from pathlib import Path
import base64, hashlib, json, zlib
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'research/kernel/recovered-roms'
DELTA=ROOT/'research/kernel/rom-deltas'
BASE='9012c24d89c338c797d3561a293bd1fd8c5c119afa483b5e6f93b93bd4842998'
CHIC='e76d560eb880e93bc4777173b537ba0bc04fec4f19f2baec7888d302fbef5bac'
CHIC2='816dbbfb476c5029eb5467749be16c64474a0cb871220a2bfbb82dde7648b437'
T540='c73763d86bcd13e931da89280b15e19f61ee707a194a6f87efd034a68c7cd625'
def digest(b):return hashlib.sha256(b).hexdigest()
def apply(source,name):
    ops=json.loads(zlib.decompress(base64.b64decode((DELTA/name).read_text().strip(),validate=True)))
    return b''.join(source[a[0]:a[0]+a[1]] if isinstance(a,list) else base64.b64decode(a,validate=True) for a in ops)
def main():
    m=json.loads((ROOT/'catalog/manifest.json').read_text())
    known={r['sha256'] for r in m['all_files'] if r['path'].rsplit('/',1)[-1].lower()=='is_dos.rom'}
    b=(ROOT/'documentation/processed/objects/90'/BASE/'is_dos.rom').read_bytes()
    assert len(b)==16384 and digest(b)==BASE
    chic=apply(b,'e76d560eb880e93b.b64')
    chic2=apply(chic,'e76d560eb880e93b-816dbbfb476c5029.b64')
    t540=b[:14344]+bytes(24)+b[14368:]
    entries=[]
    for h,data in [(CHIC,chic),(CHIC2,chic2),(T540,t540)]:
        assert h in known and len(data)==16384 and digest(data)==h, h
        p=OUT/h/'is_dos.rom'
        p.parent.mkdir(parents=True,exist_ok=True)
        if p.exists():assert p.read_bytes()==data
        else:p.write_bytes(data)
        entries.append({'sha256':h,'stored':p.relative_to(ROOT).as_posix(),'size':len(data),'origins':[r['origin']+'::'+r['path'] for r in m['all_files'] if r['sha256']==h and r['path'].lower().endswith('is_dos.rom')]})
    (OUT/'manifest.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2)+'\n')
    print('Restored and verified 3 original 16 KiB ROM images.')
if __name__=='__main__':main()
