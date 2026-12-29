"""Read-only space estimate; grouped writes and scatter loader are NOT implemented."""
import hashlib,json
from pathlib import Path
import sys
r=Path(__file__).resolve().parent
m=r/'manager';sys.path.insert(0,str(m))
from zxpack import pack,unpack
d=json.loads((m/'image.json').read_text())
trd=next(m.glob('MFS-Pentagon-Lab-*.trd')).read_bytes()
assert hashlib.sha256(trd).hexdigest()==d['sha256']
raw={}
for s in d['segments']:
 b=trd[4096+s['offset']:4096+s['offset']+s['stored_length']]
 if s['packed']==2:a=unpack(b,s['length'])
 elif not s['packed']:a=b
 else:raise ValueError('Unsupported legacy codec in this measured image')
 assert len(a)==s['length'] and hashlib.sha256(a).hexdigest()==s['sha256']
 raw[s['address']]=a
groups=[(0x8c20,0xb000+len(raw[0xb000])),(0xc600,0xd600+len(raw[0xd600])),(0xe8a0,0xea03+len(raw[0xea03]))]
entries=[];covered=set();total=len(raw[0xd800])
for lo,hi in groups:
 b=bytearray(hi-lo);used=0
 for a,v in raw.items():
  if lo<=a<hi:
   assert a+len(v)<=hi and a not in covered
   b[a-lo:a-lo+len(v)]=v;covered.add(a);used+=len(v)
 z=pack(bytes(b));assert unpack(z,len(b))==b
 total+=len(z);entries.append(dict(lo=hex(lo),hi_exclusive=hex(hi),raw=len(b),packed=len(z),gap_bytes=len(b)-used))
assert covered|{0xd800}==set(raw)
b=b''.join(v for a,v in sorted(raw.items()) if a!=0xd800)
z=pack(b);assert unpack(z,len(b))==b
print(json.dumps(dict(raw_decoder_resource=len(raw[0xd800]),groups=entries,direct_groups_total=total,scatter_stream_total=len(z)+len(raw[0xd800]),warning='Estimates only: no loader, gap contents not validated; scatter staging not implemented.'),indent=2))
