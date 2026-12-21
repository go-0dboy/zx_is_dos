from pathlib import Path
import struct,hashlib,inspect,re,json,runpy
root=Path(__file__).parent
asm=runpy.run_path(str(root/'repo-build.py'))['assemble']
raw=(root/'../stage7/ide+6.blk').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='2102a2d293fd7b1359f1e36f7a2143ec1bd8d0567026852f4ca8d8e0bee6147c'
end=raw.index(b'\xff\xff\xff\x0f');origin=0x1000+end
assert origin==0x1465
body=bytearray(raw[:end]); rel=[x[0] for x in struct.iter_unpack('<H',raw[end+4:])]
src=(root/'bounds.asm').read_text()
def assemble_at(delta):
 s=inspect.getsource(asm).replace('origin=0x8000',f'origin={origin+delta}')
 s=s.replace("elif op=='djnz':","elif op=='jr':\n    disp=n(y)-(origin+len(out)+2); assert not phase or -128<=disp<=127,(line,disp); b(0x18 if len(a)==1 else 0x20+8*CC[x],disp)\n   elif op=='djnz':")
 ns=dict(asm.__globals__);exec(s,ns)
 shifted=re.sub(r'\$1[0-5][0-9a-f]{2}\b',lambda m:f'${int(m[0][1:],16)+delta:04x}',src)
 return ns['assemble'](shifted)
a,sym=assemble_at(0);b,_=assemble_at(0x1000)
assert len(a)==len(b)
for i,(x,y) in enumerate(zip(a,b)):
 if x!=y:
  assert (y-x)==16 and i>=2,(i,x,y)
  v=int.from_bytes(a[i-1:i+1],'little');assert 0x1000<=v<origin+len(a)
  rel.append(origin+i-2)
for addr,old,new in [(0x102a,0x102f,'guard_init'),(0x1087,0x1095,'guard_read'),(0x10c6,0x10cb,'guard_write')]:
 off=addr-0x1000;assert body[off:off+3]==b'\xcd'+struct.pack('<H',old) and addr in rel
 body[off+1:off+3]=struct.pack('<H',sym[new])
body.extend(a)
assert b'\xff\xff\xff\x0f' not in body
out=bytes(body)+b'\xff\xff\xff\x0f'+b''.join(struct.pack('<H',v) for v in sorted(set(rel)))
(root/'ide+6-bounds.blk').write_bytes(out)
(root/'bounds-symbols.json').write_text(json.dumps(sym,indent=2))
(root/'bounds-symbols.h').write_text('\n'.join(f'#define OFF_{k.upper()} 0x{v-0x1000:04x}' for k,v in sym.items())+'\n')
print('body',len(body),'file',len(out),'relocs',len(set(rel)),'sha256',hashlib.sha256(out).hexdigest())
