"""Relocate actual Lab24 read-only browser away from modal screen storage."""
from pathlib import Path
import inspect,re,runpy,struct
r=Path(__file__).resolve().parent
ns=runpy.run_path(str(r.parent/'stage18/assembler.py'))
a=inspect.getsource(ns['assemble']).replace("elif op=='djnz':b(0x10,n(x)-(origin+len(out)+2))","""elif op in ('jr','djnz'):
    disp=n(y)-(origin+len(out)+2)
    assert not phase or -128<=disp<=127,(line,disp)
    b(0x10 if op=='djnz' else 0x18 if len(a)==1 else 0x20+8*CC[x],disp)""")
exec(a,ns)
src=(r.parent/'stage24/browser.asm').read_text()
i=src.index('\n pad $5400')
local,common=src[:i],src[i:].replace('pad $5400','pad $9400',1)
moves=set()
def addr(m):
    n=int(m[1],16)
    if 0x4800<=n<=0x4c20:
        moves.add(n)
        return f'${n+0x4000:04x}'
    return m[0]
local=re.sub(r'\$([0-9a-f]{4})\b',addr,local)
assert {0x4c20,0x4800,0x4bfc,0x4bfe,0x4c00,0x4c01}<=moves
assert local.count('ld a,$10')==1
local=local.replace('ld a,$10','ld a,$16',1)
local=local.replace('ld sp,$5800','ld sp,$b000',1)
needle='key_poll:\n'
assert local.count(needle)==1
local=local.replace(needle,needle+'''    ld bc,$7ffe
    in a,(c)
    bit 2,a
    jr nz,context_no
    call $d400
    or a
    jp z,keywait
    jp root_reload
context_no:
''')
# Explicit result: 0 cancel, 1 read-only root reload. Called only on M.
code,syms=ns['assemble'](local+'\nparent_end:\n'+common,0x8c20)
assert syms['parent_end']<0x9400 and 0x8c20+len(code)<0x9600
(r/'parent.bin').write_bytes(code)
(r/'parent.h').write_text(''.join(f'#define P_{k.upper()} 0x{syms[k]:04x}\n' for k in ('key_poll','keywait','parent_end','page','level','table_ptr','root_reload'))+f'#define P_LEN {len(code)}\n')
# Modal bridge: preserve caller IX/IY; same SP on return; reinitialize both
# descriptors from one stationary, immutable test fixture before each open.
nav={k:int(v,16) for k,v in re.findall(r'#define (NAV_\w+) (0x[0-9a-f]+)',(r/'nav.h').read_text())}
code=bytearray.fromhex('dd22f2d4 fd22f4d4 ed73f0d4 31e0ff 2100d5 1100e8 011000 edb0 2110d5 1120e8 014000 edb0 dd2100e8 fd2120e8 210000 cd0000 ed7bf0d4 fd2af4d4 dd2af2d4 c9')
i=code.index(bytes.fromhex('cd0000'));code[i+1:i+3]=struct.pack('<H',0xd460)
# At Lab29 #CA07, go through an intermediate CALL, then enter Lab32 nav
# without executing the original breakpoint byte #CA0A.
trampoline=bytes.fromhex('cd3dca e1 c3')+struct.pack('<H',nav['NAV_ENTER'])
assert len(code)<=0x50
(r/'modal.bin').write_bytes(code.ljust(0x50,b'\0')+trampoline.ljust(0x10,b'\0')+bytes.fromhex('2160cb e5 210000 c3')+struct.pack('<H',nav['NAV_START']))
print(f"browser #8c20..#{syms['parent_end']-1:04x}, table #8800..#8bff, common #9400, modal bridge #d400..#d469")
