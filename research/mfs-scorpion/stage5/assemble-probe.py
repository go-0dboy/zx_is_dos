from pathlib import Path
import runpy,inspect,json,struct
root=Path(__file__).resolve().parent
ns=runpy.run_path(str(root/'ref-build.py'))
src=inspect.getsource(ns['assemble'])
# Add relative branches, with signed displacement validation for both JR and DJNZ.
src=src.replace("elif op=='djnz':b(0x10,n(x)-(origin+len(out)+2))","""elif op in ('jr','djnz'):
    disp=n(y)-(origin+len(out)+2)
    assert not phase or -128<=disp<=127,(line,disp)
    b(0x10 if op=='djnz' else 0x18 if len(a)==1 else 0x20+8*CC[x],disp)""")
exec(src,ns)
text=(root/'probe.asm').read_text().replace('    di\n    ld sp,$bff0\n','').replace('    halt\n    jp finish','    ret')+'\n'+(root/'ref-ata.asm').read_text()
# normalize inline data declarations in copied driver, no change to routine instructions.
import re
text=re.sub(r'^([A-Za-z_][A-Za-z_0-9]*:)\s+([^\n]+)$',r'\1\n    \2',text,flags=re.M)
# MOA CRC table, same construction as Lab02.
table=[]
for n in range(256):
    w=n<<8
    for _ in range(8):w=((w<<1) ^ (0x1021 if w & 0x8000 else 0))&65535
    table.extend((w&255,w>>8))
text+='\ncrc_table:\n'+'\n'.join('db '+','.join(map(str,table[i:i+16])) for i in range(0,len(table),16))+'\n'
text += '\n'+(root/'bridge.asm').read_text()
code,labels=ns['assemble'](text)
assert len(code)<=0x1000
(root/'probe.bin').write_bytes(code)
(root/'probe-linked.asm').write_text(text)
(root/'symbols.json').write_text(json.dumps(labels,indent=2))
print('probe bytes',len(code), 'entry',hex(0x8000),'end',hex(0x8000+len(code)))
