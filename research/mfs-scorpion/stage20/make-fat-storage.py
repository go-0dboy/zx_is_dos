"""Experiment: four FF padding ranges, plus reversible initialized RAM hole."""
from pathlib import Path
import hashlib,json
r=Path(__file__).resolve().parent
base=(r/'../stage19/extended.rom').read_bytes();assert hashlib.sha256(base).hexdigest()=='b47a98d55563f29ccbb94ffd529ba5ca3bfa0644d64023951fc178d784314272'
assert base[:16384]==(r/'../stage11/target.rom').read_bytes()[:16384]
slots=[(0x90,0x100),(0x165,0x187),(0x18a,0x200),(0x3f00,0x3ff0)]
for a,b in slots:assert base[a:b]==b'\xff'*(b-a)
copied=[(0x298,0x410,0),(0x410,0x42e,255),(0x42e,0x483,0)]
for a,b,v in copied:assert base[a:b]==bytes([v])*(b-a)
assert base[0x13b:0x15f]==bytes.fromhex('f331e85f21000211415d01a13aedb0210060e500000021bf3c11005b014102edb0c3875d')
stub=bytearray()
w=lambda x:int(x).to_bytes(2,'little')
for a,b,v in copied:
 dst=0x5d41+(a-0x200);n=b-a
 stub+=b'\x21'+w(dst)+b'\x36'+bytes([v])+b'\x11'+w(dst+1)+b'\x01'+w(n-1)+b'\xed\xb0'
stub+=b'\xc3'+w(0x151)
assert len(stub)==42
results={}
for name,restore in [('padding',False),('restore',True)]:
 rom=bytearray(base);ranges=slots.copy()
 if restore:
  ranges[-1]=(0x3f00+len(stub),0x3ff0)
  ranges.append((0x298,0x483))
  rom[0x14e:0x151]=b'\xc3'+w(0x3f00);rom[0x3f00:0x3f00+len(stub)]=stub
 for a,b in ranges:
  # Non-original test payload; not an executable feature.
  rom[a:b]=bytes((i*73+41)&255 for i in range(b-a))
 dst=r/(name+'.rom')
 with dst.open('xb') as f:f.write(rom)
 results[name]={'payload_bytes':sum(b-a for a,b in ranges),'ranges':ranges,'bootstrap_bytes':len(stub) if restore else 0,'sha256':hashlib.sha256(rom).hexdigest(),'actual_changed_bytes':sum(x!=y for x,y in zip(base,rom))}
(r/'fat-placement.json').write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2))
