"""Lab66 releases three original ROM1 FF bytes; no additional ROM2 allocation."""
from pathlib import Path
import json,sys,hashlib
base=Path(sys.argv[1]).read_bytes()
old,new=[json.loads(Path(f).read_text()) for f in sys.argv[2:4]]
assert all(hashlib.sha256(base).hexdigest()==d['base_sha256'] for d in (old,new))
def occupied(d):return {i for r in d['patches'] for i in range(r['offset'],r['offset']+r['length'])}
a,b=map(occupied,(old,new))
assert b<a and a-b==set(range(0x49f9,0x49fc))
assert all(base[i]==255 for i in a-b)
assert new['payload_bytes']==old['payload_bytes']-3
assert new['loader_rom1_bytes']==old['loader_rom1_bytes'] and new['loader_rom2_bytes']==old['loader_rom2_bytes']
x,y=map(lambda d:{s['address']:s for s in d['original_segments']},(old,new))
assert x.keys()==y.keys()
changed=[hex(k) for k in x if x[k]['sha256']!=y[k]['sha256']]
assert changed==['0xa000','0xa800','0xb000'],changed
print('ROM1 #09F9–#09FB restored to original FF; no new allocation')
print('Creator, UI Creator-length operand and linked helper module changed:',changed)
print('ROM1/ROM2 occupied:',[(sum(i//16384==n for i in a),sum(i//16384==n for i in b)) for n in (1,2)])
# Optional actual ROM/TRD pairs: make the segment and preservation assertion concrete.
if len(sys.argv)==8:
    prev,cand=map(lambda p:Path(p).read_bytes(),sys.argv[4:6])
    assert len(prev)==len(cand)==len(base)
    assert hashlib.sha256(prev).hexdigest()==old['candidate_sha256']
    assert hashlib.sha256(cand).hexdigest()==new['candidate_sha256']
    assert all(cand[i]==base[i] for i in range(len(base)) if i not in b)
    assert all(prev[i]==cand[i] for i in range(len(base)) if i not in a)
    assert all(cand[i]==base[i] for i in a-b)
    def module(d,p):
        s=next(s for s in d['original_segments'] if s['address']==0xb000)
        t=Path(p).read_bytes()
        raw=t[4096+s['offset']:4096+s['offset']+s['stored_length']]
        assert hashlib.sha256(raw).hexdigest()==s['sha256']
        return raw
    x,y=module(old,sys.argv[6]),module(new,sys.argv[7])
    assert len(x)==len(y)==2076
    diff=[i+0xb000 for i,(v,w) in enumerate(zip(x,y)) if v!=w]
    assert len(diff)==20 and min(diff)>=0xb558 and max(diff)<0xb7e0
    print('ROM bytes outside allocation equal base; Copy/shared/menu/extra module byte-identical; 20 helper relocation bytes changed')
