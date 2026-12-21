"""Relocate Lab16 creator, unchanged algorithm; offline assembly, no ROM patch."""
import ast,hashlib,inspect,json,re,runpy
from pathlib import Path
r=Path(__file__).resolve().parent
src=r.parent/'stage16'
if not src.is_dir():src=r.parent/'stage16-restored'
def sha(b):return hashlib.sha256(b).hexdigest()
original=(src/'probe.asm').read_text()
driver=(src/'ref-ata.asm').read_text()
# All absolute SRAM references in the creator; ATA I/O operands remain unchanged.
areas=[(0x8000,0x8001,0x4000),(0x9000,0x9020,0x4700),
       (0x9200,0x9600,0x4800),(0xa000,0xa400,0x4c00),
       (0xb000,0xb200,0x5000),(0xb200,0xb400,0x5200),(0xbff0,0xbff1,0x5800)]
changed={}
def relocate(m):
    a=int(m.group(0)[1:],16)
    for start,end,new in areas:
        if start<=a<end:
            v=new+a-start
            changed[m.group(0)]=f'${v:04x}'
            return f'${v:04x}'
    if a not in (0xaa54,0xaa55):raise ValueError(f'unclassified operand: {m.group(0)}')
    return m.group(0)
# Root publication compares the high byte of the second table buffer.
assert original.count('cp $94')==1
text=re.sub(r'\$[89aAbB][0-9a-fA-F]{3}\b',relocate,original).replace('cp $94','cp $4a')+'\n'+driver
text=re.sub(r'^([A-Za-z_][A-Za-z_0-9]*:)\s+([^\n]+)$',r'\1\n    \2',text,flags=re.M)
assembler=r.parent/'stage13'/'ref-build.py'
ns=runpy.run_path(str(assembler))
a=inspect.getsource(ns['assemble'])
a=a.replace("elif op=='djnz':b(0x10,n(x)-(origin+len(out)+2))","""elif op in ('jr','djnz'):
    disp=n(y)-(origin+len(out)+2)
    assert not phase or -128<=disp<=127,(line,disp)
    b(0x10 if op=='djnz' else 0x18 if len(a)==1 else 0x20+8*CC[x],disp)""")
a=a.replace("origin=0x8000","origin=0x4000")
exec(a,ns)
code,sym=ns['assemble'](text)
assert len(code)==1735 and 0x4000+len(code)<=0x4700
# Reuse the prior compression implementation without running its ROM patcher.
p=r.parent/'stage12'/'patch-rom.py';ns2={}
exec(compile(ast.Module(body=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='pack'],type_ignores=[]),str(p),'exec'),ns2)
packed=b''.join(ns2['pack'](code))+b'\0'
out=bytearray();i=0
while i<len(packed):
    t=packed[i];i+=1
    if not t:break
    if t<128:out.extend(packed[i:i+t]);i+=t
    else:
        d=((t&7)<<8)|packed[i];i+=1
        assert 0<d<=len(out)
        for _ in range(((t>>3)&15)+3):out.append(out[-d])
assert bytes(out)==code and i==len(packed)
(r/'overlay.asm').write_text(text)
(r/'overlay.bin').write_bytes(code)
(r/'overlay.lz').write_bytes(packed)
meta={'origin':0x4000,'end_exclusive':0x4000+len(code),'code_bytes':len(code),'compressed_bytes':len(packed),'sha256':sha(code),'input_sha256':{f:sha((src/f).read_bytes()) for f in ('probe.asm','ref-ata.asm')},'assembler_sha256':sha(assembler.read_bytes()),'relocation':changed,'symbols':sym}
(r/'placement.json').write_text(json.dumps(meta,indent=2)+'\n')
print(f'creator: {len(code)} bytes, compressed {len(packed)} including terminator')
