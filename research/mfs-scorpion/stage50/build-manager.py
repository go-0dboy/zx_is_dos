from pathlib import Path
import runpy,inspect,json
r=Path(__file__).resolve().parent
old=(r.parent/'stage49/creator.asm').read_text();s=old
def replace(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
ns=runpy.run_path(str(r.parent/'stage18/assembler.py'))
a=inspect.getsource(ns['assemble']).replace("elif op=='djnz':b(0x10,n(x)-(origin+len(out)+2))","""elif op in ('jr','djnz'):
    disp=n(y)-(origin+len(out)+2)
    assert not phase or -128<=disp<=127,(line,disp)
    b(0x10 if op=='djnz' else 0x18 if len(a)==1 else 0x20+8*CC[x],disp)""")
exec(a,ns)
code,labels=ns['assemble'](old,0x4000)
assert code[:labels['local_end']-0x4000]==(r/'base-creator.bin').read_bytes()
replace('    ld ($4700),a\n    ld ($4701),a','    ld ($4700),a\n    ld ($4701),a\n    ld ($8200),a\n    ld ($820e),a')
replace('    cp 1\n    jp nz,error_selection\n    ld a,($4716)','    cp 4\n    jp nc,error_selection\n    ld a,($4716)')
replace('    call find_gap','    call $bd00')
replace('    jr z,append_region\n    ld hl,(gap_ptr)','    jr z,append_region\n    cp 2\n    jp z,list_done\n    ld hl,(gap_ptr)')
start=s.index('find_gap:\n');end=s.index('local_end:',start)
s=s[:start]+'''list_done:
    call $bd03
    jp preflight_only
'''+s[end:]
code,labels=ns['assemble'](s,0x4000)
creator=code[:labels['local_end']-0x4000]
assert len(creator)<=0x700
assert code[0x5400:]==(r/'base-common.bin').read_bytes()
(r/'creator.asm').write_text(s);(r/'creator.bin').write_bytes(creator)
(r/'symbols.json').write_text(json.dumps(labels,indent=2))
# Resolve external helper symbols from exact generated manager.
helper=(r/'helper.asm').read_text()
for k,v in labels.items():helper=helper.replace('@'+k+'@',f'${v:04x}')
data,syms=ns['assemble'](helper,0xbd00)
assert len(data)<=0x2d0, len(data)
(r/'helper.bin').write_bytes(data);(r/'helper-symbols.json').write_text(json.dumps(syms,indent=2))
print('manager',len(creator),'helper',len(data))
