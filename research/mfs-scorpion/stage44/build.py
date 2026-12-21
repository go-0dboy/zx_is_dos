"""Pack the already tested Lab43 boot segments; use existing Lab24 LZ format.
Source below #8000, destination in RAM2/RAM6, temporary stack in RAM2.
"""
from pathlib import Path
import ast,hashlib,inspect,json,runpy,struct
r=Path(__file__).resolve().parent
lab=r.parent/'stage43'
old=(lab/'MFS-Pentagon-Lab-43-manage.trd').read_bytes()
meta=json.loads((lab/'image.json').read_text())
assert hashlib.sha256(old).hexdigest()==meta['sha256']
def sha(b):return hashlib.sha256(b).hexdigest()
def w(x):return struct.pack('<H',x)
p=r.parent/'stage12/patch-rom.py';q={}
exec(compile(ast.Module(body=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='pack'],type_ignores=[]),str(p),'exec'),q)
ns=runpy.run_path(str(r.parent/'stage18/assembler.py'))
a=inspect.getsource(ns['assemble']).replace("elif op=='djnz':b(0x10,n(x)-(origin+len(out)+2))","""elif op in ('jr','djnz'):
    disp=n(y)-(origin+len(out)+2)
    assert not phase or -128<=disp<=127,(line,disp)
    b(0x10 if op=='djnz' else 0x18 if len(a)==1 else 0x20+8*CC[x],disp)""")
exec(a,ns)
src=(r.parent/'stage24/loader.asm').read_text()
src='org $c600\n'+src[src.index('unpack:\n'):src.index('packed_common:\n')]
decoder,syms=ns['assemble'](src,0xc600)
assert len(decoder)<256 and syms['unpack']==0xc600
def decode(b):
 out=bytearray();i=0
 while i<len(b):
  t=b[i];i+=1
  if not t:assert i==len(b);return bytes(out)
  if t<128:out.extend(b[i:i+t]);i+=t
  else:
   d=((t&7)<<8)|b[i];i+=1
   assert 0<d<=len(out)
   for _ in range(((t>>3)&15)+3):out.append(out[-d])
 raise AssertionError('no terminator')
chunks=[(0xc600,decoder,decoder,False,'unpacker')]
for m in meta['segments']:
 a=m['offset']+4096;b=old[a:a+m['length']];assert sha(b)==m['sha256']
 pack=b''.join(q['pack'](b))+b'\0';assert decode(pack)==b
 use=len(pack)<len(b)
 chunks.append((m['address'],b,pack if use else b,use,m['name']))
ranges=sorted((a,a+len(b)) for a,b,*_ in chunks)
assert all(0x8000<=a<z<=0x10000 and not(a<0xbff0 and z>0xbfd0) for a,z in ranges)
assert all(x[1]<=y[0] for x,y in zip(ranges,ranges[1:]))
prefix=bytes.fromhex('f3 01fd7f 3e16 ed79 31f0bf')
suffix=bytes.fromhex('c300d6')
def copy(off,a,n,packed):
 return bytes.fromhex('2a535c11')+w(off)+bytes.fromhex('1911')+w(a)+(bytes.fromhex('cd00c6') if packed else b'\x01'+w(n)+bytes.fromhex('edb0'))
offset=5+len(prefix)+len(suffix)+sum(len(copy(0,0,0,c[3])) for c in chunks)
loader=bytearray(prefix);payload=bytearray();manifest=[]
for a,b,raw,packed,name in chunks:
 loader+=copy(offset+len(payload),a,len(raw),packed)
 manifest.append(dict(address=a,length=len(b),stored_length=len(raw),offset=offset+len(payload),packed=packed,name=name,sha256=sha(b)))
 payload+=raw
loader+=suffix;assert offset==5+len(loader)
def line(n,b):return struct.pack('>H',n)+w(len(b)+1)+b+b'\r'
basic=line(0,b'\xea'+loader+payload)+line(1,b'\xfd\xb0"32767":\xf9\xc0(\xbe\xb0"23635"+\xb0"256"*\xbe\xb0"23636"+\xb0"5")')
assert 24000+len(basic)+512<0x8000
record=basic+b'\x80\xaa\x01\x00\x00';n=(len(record)+255)//256
disk=bytearray(655360);disk[:16]=b'boot    B'+w(len(basic))+w(len(basic))+bytes([n,0,1]);disk[4096:4096+len(record)]=record
s=8*256;disk[s+225:s+231]=bytes([(16+n)%16,(16+n)//16,0x16,1,(2544-n)&255,(2544-n)>>8]);disk[s+231]=0x10;disk[s+233:s+242]=b' '*9;disk[s+245:s+253]=b'MFS LAB '
p=r/'MFS-Pentagon-Lab-44-packed.trd';p.write_bytes(disk)
meta={'sha256':sha(disk),'basic_bytes':len(basic),'loader_bytes':len(loader),'payload_bytes':len(payload),'allocated_sectors':n,'segments':manifest,'unpacked_bytes':sum(len(x[1]) for x in chunks),'basic_headroom':32767-24000-512-len(basic)}
(r/'image.json').write_text(json.dumps(meta,indent=2)+'\n')
(r/'image-layout.h').write_text('static const Chunk chunks[]={\n'+''.join(f'  {{0x{x["address"]:04x}, {x["length"]}, {x["offset"]}, {x["stored_length"]}, {int(x["packed"])}}},\n' for x in manifest)+'};\n'+f'#define Z80_PAYLOAD_BYTES {len(payload)}\n#define BASIC_BOOT_BYTES {len(basic)}\n'+(lab/'image-layout.h').read_text().split('#define BROWSER_ERROR_WAIT ')[1].join(['#define BROWSER_ERROR_WAIT ','']))
(r/'parent.h').write_bytes((lab/'parent.h').read_bytes())
print(json.dumps({k:v for k,v in meta.items() if k!='segments'},indent=2))
