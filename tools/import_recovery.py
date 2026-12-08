#!/usr/bin/env python3
"""Import the exact locally verified recovery bundle. Reject unexpected bytes."""
from pathlib import Path,PurePosixPath
import hashlib,json,zipfile
ROOT=Path(__file__).resolve().parents[1]
ZIP=ROOT/'isdos-recovery-2026-12-08.zip'
EXPECTED='ab6e6ae6c3d92a44ea6fef9d6864f8c634ceeb8ae929409de7f5077de09a7183'
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    assert sha(ZIP.read_bytes())==EXPECTED,'unexpected recovery archive'
    old=json.loads((ROOT/'catalog/manifest.json').read_text(encoding='utf-8'))
    needed={r['sha256'] for r in old['all_files']}-{r['sha256'] for r in old['records']}
    assert len(needed)==1734
    known={r['sha256']:r['size'] for r in old['all_files']}
    with zipfile.ZipFile(ZIP) as z:
        assert z.testzip() is None
        mp='archive/recovered/manifest.json';m=json.loads(z.read(mp))
        assert {r['sha256'] for r in m['objects']}==needed and len(m['objects'])==len(needed)
        expected={mp}
        for r in m['objects']:
            h=r['sha256'];assert r['stored']=='archive/recovered/objects/'+h[:2]+'/'+h
            assert r['size']==known[h]
            expected.add(r['stored'])
        assert len(m['media'])==1
        med=m['media'][0];assert med['stored']=='archive/media/Classic-Disk03/3.TD0'
        assert med['sha256']==next(x['sha256'] for x in old['disks'] if x['origin']=='isdos_Ilyasov_old.zip::3.TD0')
        expected.add(med['stored'])
        assert set(z.namelist())==expected and len(z.namelist())==len(expected)
        for r in m['objects']+m['media']:
            b=z.read(r['stored']);assert len(b)==r['size'] and sha(b)==r['sha256']
        for name in sorted(expected):
            p=ROOT/name; b=z.read(name)
            if p.exists():assert p.read_bytes()==b,p
        for name in sorted(expected):
            p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(name))
            assert p.read_bytes()==z.read(name)
    print('Verified and imported 1734 original objects and exact Disk03 TD0')
if __name__=='__main__':main()
