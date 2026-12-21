from pathlib import Path
import struct,hashlib,runpy,inspect,re,json
r=Path(__file__).resolve().parent
raw=(r/'original.blk').read_bytes();assert hashlib.sha256(raw).hexdigest()=='2102a2d293fd7b1359f1e36f7a2143ec1bd8d0567026852f4ca8d8e0bee6147c'
end=raw.index(b'\xff\xff\xff\x0f');assert end==0x465
body=bytearray(raw[:end]);rel=[x[0] for x in struct.iter_unpack('<H',raw[end+4:])]
ns=runpy.run_path(str(r/'assembler.py'));src=inspect.getsource(ns['assemble'])
src=src.replace("elif op=='djnz':b(0x10,n(x)-(origin+len(out)+2))","""elif op in ('jr','djnz'):
    disp=n(y)-(origin+len(out)+2)
    assert not phase or -128<=disp<=127,(line,disp)
    b(0x10 if op=='djnz' else 0x18 if len(a)==1 else 0x20+8*CC[x],disp)""")
exec(src,ns)
source=(r/'lba-driver.asm').read_text()
source=re.sub(r'^([A-Za-z_][A-Za-z_0-9]*:)\s+([^\n]+)$',r'\1\n    \2',source,flags=re.M)
def assemble(delta):
 shifted=re.sub(r'\$1[0-9a-f]{3}\b',lambda m:f'${int(m[0][1:],16)+delta:04x}',source)
 return ns['assemble'](shifted,origin=0x1465+delta)
a,sym=assemble(0);b,_=assemble(0x1000)
assert len(a)==len(b)
for i,(x,y) in enumerate(zip(a,b)):
 if x!=y:
  assert y-x==16 and i>=1,(i,x,y)
  v=int.from_bytes(a[i-1:i+1],'little');assert 0x1000<=v<=0x1465+len(a),(hex(v),i)
  rel.append(0x1465+i-2)
for addr,old,new in [(0x102a,0x102f,'new_init'),(0x1087,0x1095,'new_read'),(0x10c6,0x10cb,'new_write')]:
 off=addr-0x1000;assert body[off:off+3]==b'\xcd'+struct.pack('<H',old) and addr in rel
 body[off+1:off+3]=struct.pack('<H',sym[new])
body.extend(a);assert b'\xff\xff\xff\x0f' not in body
suffix=b'\xff\xff\xff\x0f'+b''.join(struct.pack('<H',v) for v in sorted(set(rel)))
(r/'mfs-lba.blk').write_bytes(body+suffix)
body[sym['maintenance_slot']-0x1000]=2
(r/'mfs-lba-maint.blk').write_bytes(body+suffix)
(r/'driver-symbols.json').write_text(json.dumps(sym,indent=2))
(r/'driver-symbols.h').write_text('\n'.join(f'#define OFF_{k.upper()} 0x{v-0x1000:04x}' for k,v in sym.items())+'\n')
print('body',len(body),'file',len(body)+len(suffix),'relocs',len(set(rel)), 'end',hex(sym['resident_end']))
