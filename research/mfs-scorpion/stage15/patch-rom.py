from pathlib import Path
import runpy,inspect,hashlib,json
r=Path(__file__).resolve().parent
ns=runpy.run_path(str(r/'ref-build.py'))
src=inspect.getsource(ns['assemble'])
src=src.replace("elif op=='djnz':b(0x10,n(x)-(origin+len(out)+2))","""elif op in ('jr','djnz'):
    disp=n(y)-(origin+len(out)+2)
    assert not phase or -128<=disp<=127,(line,disp)
    b(0x10 if op=='djnz' else 0x18 if len(a)==1 else 0x20+8*CC[x],disp)""")
exec(src,ns)
code,labels=ns['assemble']((r/'fdd-rom.asm').read_text(),0x83f)
base=(r/'../stage11/target.rom').read_bytes()
assert hashlib.sha256(base).hexdigest()=='5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93'
rom=bytearray(base)
for pos,data in [(0x4000+0x83f,code),(0x4000+0x3d88,bytes.fromhex('c33f08')),(0x4000+0x3d8b,b'\xc3'+labels['fdd_write_track'].to_bytes(2,'little'))]:
 assert rom[pos:pos+len(data)]==b'\xff'*len(data)
 rom[pos:pos+len(data)]=data
assert len(code)<=450
(r/'fdd-rom.bin').write_bytes(code)
(r/'experimental.rom').write_bytes(rom)
(r/'fdd-symbols.json').write_text(json.dumps(labels,indent=2))
print('ROM driver',len(code),'bytes, read 3d88, write 3d8b, changed',sum(a!=b for a,b in zip(base,rom)),'bytes')
