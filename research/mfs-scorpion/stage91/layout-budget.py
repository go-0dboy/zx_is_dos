"""Measure actual ROM1 windows and reuse the existing Lab85 ZXPACK codec."""
from pathlib import Path
import sys,hashlib,json
r=Path(__file__).resolve().parent
sys.path.insert(0,str(r.parent/'stage85/manager'))
import zxpack
base=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(base).hexdigest()=='a5b1986a40426b1715fdbbc4f07fabdef0b5ed8d1fb260051becf8307f8cf168'
ranges1=[(0x097d,0x0a01),(0x0af7,0x0e00),(0x38b9,0x3c30)]
ranges0=[(0x386a,0x3cb4),(0x3cb7,0x4000)]
for start,end in ranges1:assert base[0x4000+start:0x4000+end]==b'\xff'*(end-start)
for start,end in ranges0:assert base[start:end]==b'\xff'*(end-start)
available=sum(e-s for s,e in ranges1)
layout=json.loads((r/'layout91-poly.json').read_text())
report={'base':hashlib.sha256(base).hexdigest(),'rom1_verified_windows':[dict(start=hex(s),end_exclusive=hex(e),bytes=e-s) for s,e in ranges1],
'rom0_ff_candidates':[dict(start=hex(s),end_exclusive=hex(e),bytes=e-s) for s,e in ranges0],
'rom1_available':available,'transport':layout['transport'],'guest':layout['bytes'],'direct_deficit':layout['transport']+layout['bytes']-available,'compression':{}}
for n in ('validator-poly.local','validator-poly-alt.local'):
 b=(r/n).read_bytes();p=zxpack.pack(b);assert zxpack.unpack(p,len(b))==b
 report['compression'][n]={'bytes':len(p),'decoder_bytes':68,'shortfall_without_loader':len(p)+68-(available-layout['transport'])}
print(json.dumps(report,indent=2))
