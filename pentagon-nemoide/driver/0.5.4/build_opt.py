from pathlib import Path
import struct,hashlib,inspect,re,json
from build import assemble
root=Path(__file__).parent
p=(root/'original-ide+5.blk').read_bytes(); assert p[1000:1004]==b'\xff\xff\xff\x0f'
body=bytearray(p[:1000]); rel=[x[0] for x in struct.iter_unpack('<H',p[1004:])]
src=(root/'optimize.asm').read_text(); origin=0x10b5
# Each replacement region is explicitly bounded; assembler validates negative padding.
def asm(delta):
 s=inspect.getsource(assemble).replace('origin=0x8000',f'origin={origin+delta}')
 s=s.replace("elif op=='pad':b(*([0]*(n(x)-origin-len(out))))", "elif op=='pad':\n    assert n(x)>=origin+len(out),(line,hex(origin+len(out)));b(*([0]*(n(x)-origin-len(out))))")
 s=s.replace("elif op=='djnz':", "elif op=='jr':\n    disp=n(y)-(origin+len(out)+2); assert not phase or -128<=disp<=127,(line,disp); b(0x18 if len(a)==1 else 0x20+8*CC[x],disp)\n   elif op=='djnz':")
 s=s.replace("elif op=='in':assert x=='a' and y=='(c)';b(0xed,0x78)","elif op=='in':assert x=='a';b(0xed,0x78) if y=='(c)' else b(0xdb,n(y[1:-1]))")
 s=s.replace("elif op=='out':assert x=='(c)' and y=='a';b(0xed,0x79)","elif op=='out':assert y=='a';b(0xed,0x79) if x=='(c)' else b(0xd3,n(x[1:-1]))")
 ns=dict(assemble.__globals__);exec(s,ns)
 source=re.sub(r'\$1[0-4][0-9a-f]{2}\b',lambda m:f'${int(m[0][1:],16)+delta:04x}',src)
 return ns['assemble'](source)
a,syms=asm(0); b,_=asm(0x1000); assert len(a)==len(b)
regions=[(0x10b5,0x10c6),(0x10cb,0x1117),(0x111e,0x1128),(0x119f,0x126f),(0x129b,0x12a7),(0x13e8,origin+len(a))]
for x,y in [(0x10c6,0x10cb),(0x1117,0x111e),(0x1128,0x119f),(0x126f,0x129b),(0x12a7,0x13e8)]:assert not any(a[x-origin:y-origin]),(hex(x),hex(y))
rel=[v for v in rel if not any(x<=v<y for x,y in regions)]
for i,(x,y) in enumerate(zip(a,b)):
 if x!=y:
  assert (y-x)==16 and i>=2,(i,x,y)
  v=int.from_bytes(a[i-1:i+1],'little'); assert 0x1000<=v<origin+len(a)
  rel.append(origin+i-2)
for x,y in regions:body[x-0x1000:y-0x1000]=a[x-origin:y-origin]
assert b'\xff\xff' not in body
out=bytes(body)+b'\xff\xff\xff\x0f'+b''.join(struct.pack('<H',v) for v in sorted(set(rel)))
(root/'ide+6.blk').write_bytes(out)
(root/'symbols-opt.json').write_text(json.dumps(syms,indent=2))
print('body',len(body),'file',len(out),'relocs',len(set(rel)),hashlib.sha256(out).hexdigest(),syms)
