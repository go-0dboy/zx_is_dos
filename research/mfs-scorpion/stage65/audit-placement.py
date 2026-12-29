"""Conservative direct-reference audit, not a proof of reachability."""
from pathlib import Path
import sys,re,json,hashlib
r=Path(__file__).resolve().parent
layout=json.loads((r/'native-layout.json').read_text())
base=Path(sys.argv[1]).read_bytes();new=Path(sys.argv[2]).read_bytes();orig=Path(sys.argv[3]).read_bytes()
assert len(base)==len(new)==len(orig)==524288
assert hashlib.sha256(base).hexdigest()==layout['base_sha256']
assert hashlib.sha256(new).hexdigest()==layout['candidate_sha256']
ranges=layout['patches']
changed={i for i,(a,b) in enumerate(zip(base,new)) if a!=b}
allowed={i for x in ranges for i in range(x['offset'],x['offset']+x['length'])}
assert changed<=allowed
print('Candidate changed pages relative to original:')
for n in range(32):
 a=n*16384;b=a+16384;diff=sum(x!=y for x,y in zip(orig[a:b],new[a:b]))
 if diff:print(n,diff)
assert new[:0x4000]==orig[:0x4000] and new[0xc000:]==orig[0xc000:]
print('FATALLx, ROM48, other slots: identical to original')
for bank in (1,2):
 def hit(addr):return any(x['bank']==bank and x['address']<=addr<x['address']+x['length'] for x in ranges if x['kind']!='menu label')
 refs=[]
 for line in Path(sys.argv[bank+3]).read_text().splitlines():
  q=re.match(r'([0-9a-f]{4})\s+(call|jp)\s+(?:[a-z]+,)?#([0-9a-f]{4})\b',line,re.I)
  if q:
   a=int(q[1],16);t=int(q[3],16)
   if not hit(a) and hit(t):refs.append((a,t,q[2]))
 print(f'Bank {bank} linear direct-ref candidates from outside patched regions: {len(refs)}')
 for a,t,op in refs:print(f'{a:04X} {op} {t:04X}')
print('Direct branch candidates may be code or data; remaining indirect/cross-bank references not enumerated.')
