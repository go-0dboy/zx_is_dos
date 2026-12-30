"""Lab70: no new occupied addresses and exact dictionary-decoded equivalence."""
from pathlib import Path
import hashlib,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'manager'))
from zxpack import unpack
from pack_dict import unpack_dict
base=Path(sys.argv[1]).read_bytes()
old,new=[json.loads(Path(f).read_text()) for f in sys.argv[2:4]]
prev,cand=[Path(f).read_bytes() for f in sys.argv[4:6]]
sha=lambda b:hashlib.sha256(b).hexdigest()
assert len(base)==len(prev)==len(cand)==524288
assert all(sha(base)==d['base_sha256'] for d in (old,new))
assert sha(prev)==old['candidate_sha256'] and sha(cand)==new['candidate_sha256']
def occupied(d):return {i for r in d['patches'] for i in range(r['offset'],r['offset']+r['length'])}
a,b=map(occupied,(old,new))
released=set(range(0x5f00,0x5f16))|set(range(0x49fd,0x4a00))|set(range(0x4b17,0x4b1d))
assert b<=a and a-b==released and len(released)==31
assert all(cand[i]==base[i] for i in range(len(base)) if i not in b)
assert all(prev[i]==cand[i] for i in range(len(base)) if i not in a)
assert all(base[i]==255 for i in released)
assert new['payload_bytes']==old['payload_bytes']-25
assert new['loader_rom1_bytes']==old['loader_rom1_bytes']-6
for k in ('loader_rom2_bytes','original_segments','omitted_segments','grouped_zero_bytes','bank6_grouped_zero_bytes'):assert old[k]==new[k],k
def chunks(d,rom):
 p=b''.join(rom[x['offset']:x['offset']+x['length']] for x in d['patches'] if x['kind']=='payload')
 start=d['staging'][0]
 return [(x,p[x['source']-start:x['source']-start+x['stored']]) for x in d['segments']]
oc,nc=chunks(old,prev),chunks(new,cand)
assert len(oc)==len(nc)==5
decoded={}
for (x,u),(y,v) in zip(oc,nc):
 assert all(x[k]==y[k] for k in ('address','length','mode','sha256'))
 if x['mode']==2:
  k=x['address'];d=next(d for d in new['dictionaries'] if d['target']==k)
  if k==0x8c20:
   assert (d['prefix_start'],d['prefix_end'])==(k-32640,0x4000)
   prefix=cand[0xc000+d['prefix_start']:0x10000]
  else:
   assert k==0xc700 and (d['prefix_start'],d['prefix_end'])==(0x8c20,0xb81c)
   prefix=decoded[0x8c20]
  assert sha(prefix)==d['prefix_sha256']
  raw,refs=unpack_dict(v,x['length'],prefix,k-d['prefix_end'])
  assert raw==unpack(u,x['length']) and sha(raw)==x['sha256'] and refs==d['references']
  decoded[k]=raw
  print(f'#{k:04X}: {len(u)} -> {len(v)} packed bytes, {refs} dictionary source bytes, exact decoded data')
 else:assert u==v
print('ROM1/ROM2 occupied:',[(sum(i//16384==n for i in a),sum(i//16384==n for i in b)) for n in (1,2)])
print('31 original FF bytes released; no new address occupied; all decoded/raw resources identical.')
