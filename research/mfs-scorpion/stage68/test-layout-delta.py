"""Verify Lab68 releases exactly 43 bytes, retains all other runtime resources."""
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
def occupied(d):return {i for r in d['patches'] for i in range(r['offset'],r['offset']+r['length'])}
a,b=map(occupied,(old,new))
released=set(range(0xae63,0xae81))|set(range(0x4b1b,0x4b20))|set(range(0x49f9,0x4a01))
assert b<=a and a-b==released and len(released)==43
assert all(cand[i]==base[i] for i in released)
assert all(base[i]==255 for i in released if i//16384==1)
assert all(cand[i]==base[i] for i in range(len(base)) if i not in b)
assert all(prev[i]==cand[i] for i in range(len(base)) if i not in a)
assert new['payload_bytes']==old['payload_bytes']-43
for key in ('loader_rom1_bytes','loader_rom2_bytes','original_segments','grouped_zero_bytes'):assert old[key]==new[key],key
assert new['bank6_grouped_zero_bytes']==2240==old['bank6_grouped_zero_bytes']-211
o=new['omitted_segments'];assert len(o)==1 and o[0] in old['original_segments'] and (o[0]['address'],o[0]['length'])==(0xc600,45)
def payload(d,rom):return b''.join(rom[x['offset']:x['offset']+x['length']] for x in d['patches'] if x['kind']=='payload')
def chunks(d,rom):
 p=payload(d,rom);start=d['staging'][0]
 return [(x,p[x['source']-start:x['source']-start+x['stored']]) for x in d['segments']]
oc,nc=chunks(old,prev),chunks(new,cand)
for i,((x,u),(y,v)) in enumerate(zip(oc,nc)):
 if i==2:
  assert (x['address'],x['length'],x['stored'])==(0xc600,4115,1429)
  assert (y['address'],y['length'],y['stored'])==(0xc700,3859,1386)
  assert unpack(u,x['length'])[256:]==unpack(v,y['length'])
 else:
  assert u==v
  assert {k:v for k,v in x.items() if k!='source'}=={k:v for k,v in y.items() if k!='source'}
  assert y['source']==x['source']-(43 if i>2 else 0)
print('Exactly 43 bytes released, no new occupied ROM bytes')
print('ROM1/ROM2 occupied:',[(sum(i//16384==n for i in a),sum(i//16384==n for i in b)) for n in (1,2)])
print('ROM2 #2E63–#2E80 and 13 ROM1 original FF bytes restored')
print('All retained ZX0/raw resources identical after decoding; 256 bytes of bank6 excluded')
