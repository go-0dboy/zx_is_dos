"""Relocate bounded original clear + palette. Compose a diagnostic Z80 bridge."""
from pathlib import Path
import hashlib
r=Path(__file__).resolve().parent
raw=(r.parent/'stage25/private/ProfRomZS256_v4n.rom').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='307e1099f34a8ad32bb21dc396d03070e7f2b4b67dbb7c9d24b91801992c6d45'
rom=[raw[i:i+0x4000] for i in range(0,len(raw),0x4000)]
# Frame wrapper -> bounded transition, then JMP into the existing initial-menu loop.
# At transition, IX/IY were restored by Lab28. Clear control saves AF/BC/DE/HL
# across its renderer; follow it with the observed printable space.
base=0xcb60
glue=bytearray.fromhex('f5c5d5e5 cd0000 e1d1c1f1 3e20cd50c8 21000022a2e8 3e01fe01373e08 cd0000 dd770e c300ca')
out=bytearray(glue)
maps={}
def block(bank,start,end):
    p=base+len(out)
    out.extend(rom[bank][start:end])
    for i in range(start,end):maps[bank,i]=p+i-start
    return p
clear=block(2,0x3907,0x3935)
# Fail closed if branch of the original control dispatcher would keep running.
out.append(0x76)
row=block(2,0x36a9,0x36d1)
style=block(5,0x16bf,0x16f4)
table1=block(5,0x16f5,0x1729)
table2=block(5,0x1729,0x1761)
# #3965,#3969,#396D: latch renderer flag for this observed descriptor only.
latch=base+len(out); out.extend(bytes.fromhex('fdcb09d6 fdcb0946 c8 76'))
assert rom[2][0x3965:0x396e]==bytes.fromhex('fdcb09d6fdcb0946c8')
def word(p,v):out[p-base:p-base+2]=v.to_bytes(2,'little')
def patch(bank,pc,opcode,old,new):
    assert rom[bank][pc:pc+3]==bytes([opcode])+old.to_bytes(2,'little')
    word(maps[bank,pc]+1,new)
word(base+5,clear)
assert glue[29]==0xcd
word(base+30,style)
patch(2,0x3912,0xcd,0x36a9,row)
patch(2,0x3929,0x32,0xe3b3,0xe8ab)
assert rom[2][0x392c:0x3930]==bytes.fromhex("dd2ab4e3")
word(maps[2,0x392c]+2,0xe8ac)
patch(2,0x36a9,0xcd,0x3965,latch)
# Original helpers in Lab27 (first segment B3 bytes, then #3993–#39E1).
glyph=lambda addr:0xc700+0xb3+addr-0x3993
patch(2,0x36ac,0xcd,0x39b3,glyph(0x39b3))
patch(2,0x36c5,0xcd,0x39c1,glyph(0x39c1))
patch(5,0x16c3,0x11,0x1729,table2)
patch(5,0x16cf,0x11,0x16f5,table1)
patch(5,0x16c6,0x3a,0xe005,0xe8a9)
patch(5,0x16d2,0x3a,0xe048,0xe8aa)
assert base+len(out)<0xcd00
(r/'transition.bin').write_bytes(out)
(r/'transition.h').write_text(f'#define TRANS 0x{base:04x}\n#define TRANS_LEN {len(out)}\n#define T_CLEAR 0x{clear:04x}\n#define T_ROW 0x{row:04x}\n#define T_PIXEL 0x{maps[2,0x36bb]:04x}\n#define T_ATTR 0x{maps[2,0x36cc]:04x}\n#define T_STYLE 0x{style:04x}\n')
print(f'transition {len(out)} bytes, clear {clear:04x}, row {row:04x}, style {style:04x}, local SHA256 {hashlib.sha256(out).hexdigest()}')
