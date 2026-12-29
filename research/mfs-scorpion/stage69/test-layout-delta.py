"""Lab69: verify exact restored routine, original FF additions, and identical decoded resources."""
from pathlib import Path
import json,sys,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent/'manager'))
from zxpack import unpack
base=Path(sys.argv[1]).read_bytes()
old,new=[json.loads(Path(f).read_text()) for f in sys.argv[2:4]]
prev,cand=[Path(f).read_bytes() for f in sys.argv[4:6]]
sha=lambda b:hashlib.sha256(b).hexdigest()
assert len(base)==len(prev)==len(cand)==524288
assert all(sha(base)==d['base_sha256'] for d in (old,new))
assert sha(prev)==old['candidate_sha256'] and sha(cand)==new['candidate_sha256']
def occupied(d):
 return {i for r in d['patches'] for i in range(r['offset'],r['offset']+r['length'])}
a,b=map(occupied,(old,new))
released=set(range(0xb22b,0xb251))|set(range(0xa8ac,0xa8b0))
added=set(range(0x49f9,0x4a00))|set(range(0x4b17,0x4b1d))|set(range(0x5f00,0x5f16))
assert a-b==released and b-a==added and len(released)-len(added)==7
assert all(base[i]==255 for i in added)
assert all(cand[i]==base[i] for i in range(len(base)) if i not in b)
union=a|b
assert all(prev[i]==cand[i] for i in range(len(base)) if i not in union)
assert new['payload_bytes']==old['payload_bytes']-2
assert new['loader_rom2_bytes']==old['loader_rom2_bytes']-11
assert new['loader_rom1_bytes']==old['loader_rom1_bytes']+6
for key in ('original_segments','omitted_segments','grouped_zero_bytes','bank6_grouped_zero_bytes'):
 assert old[key]==new[key],key
def chunks(d,rom):
 p=b''.join(rom[x['offset']:x['offset']+x['length']] for x in d['patches'] if x['kind']=='payload')
 start=d['staging'][0]
 return [(x,p[x['source']-start:x['source']-start+x['stored']]) for x in d['segments']]
oc,nc=chunks(old,prev),chunks(new,cand)
assert len(oc)==len(nc)==5
for (x,u),(y,v) in zip(oc,nc):
 assert all(x[k]==y[k] for k in ('address','length','mode','sha256'))
 if x['mode']==2:
  assert y['stored']==x['stored']-1
  assert unpack(u,x['length'])==unpack(v,y['length'])
 else:assert u==v
# First seven bytes removed from old entry: LD BC,7FFD / LD A,6 / OUT (C),A.
assert prev[0xa904:0xa90b]==bytes.fromhex('01fd7f3e06ed79')
assert cand[0xa900:0xa904]==prev[0xa900:0xa904]
assert cand[0xa904]==0x21
print('ROM1/ROM2 occupied:',[(sum(i//16384==n for i in a),sum(i//16384==n for i in b)) for n in (1,2)])
assert cand[0xb22b:0xb26a]==base[0xb22b:0xb26a]
print('42 ROM2 bytes released; 35 original ROM1 FF occupied; net -7. Full #322B..#3269 restored.')
print('Two ZX0 streams one byte smaller each. All raw and decoded payload resources identical.')
