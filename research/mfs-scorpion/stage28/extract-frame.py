"""Local extraction of original ProfROM ROM5 frame, no-title branch and original table."""
from pathlib import Path
import json,hashlib
r=Path(__file__).resolve().parent
raw=(r.parent/'stage25/private/ProfRomZS256_v4n.rom').read_bytes()
assert len(raw)==262144 and hashlib.sha256(raw).hexdigest()=='307e1099f34a8ad32bb21dc396d03070e7f2b4b67dbb7c9d24b91801992c6d45'
src=raw[5*16384:6*16384]
base,bridge,save=0xc900,0xc850,0xe880
sections=[(0x15ff,0x167a),(0x1694,0x16b3),(0x1761,0x1779)]
rst=[0x1658,0x165d,0x16a6,0x16ad,0x16b1]
mapping={};out=bytearray()
for i,(lo,hi) in enumerate(sections):
    for p in range(lo,hi):
        mapping[p]=base+len(out)
        if p in rst:
            assert src[p]==0xd7
            out.extend(bytes([0xcd,bridge&255,bridge>>8]))
        else:out.append(src[p])
    # Reject unsupported nonzero title branch (never executed in selected reference).
    if i==0:out.append(0x76)
patches=[]
def word(p,opcode,old,new):
    assert src[p:p+3]==bytes([opcode,old&255,old>>8])
    j=mapping[p]-base
    out[j+1:j+3]=new.to_bytes(2,'little')
    patches.append(dict(rom_address=p,old=old,new=new,kind='word'))
word(0x1600,0x11,0xf63b,save)
word(0x1694,0x21,0xf63b,save)
word(0x162e,0x11,0x1761,mapping[0x1761])
for p in (0x163e,0x1667):word(p,0xcd,0x16a0,mapping[0x16a0])
for p,target,op in [(0x1646,0x1660,0x28),(0x165e,0x1650,0x10),(0x1678,0x1694,0x28),(0x16ae,0x16ac,0x10)]:
    assert src[p]==op and int.from_bytes(src[p+1:p+2],'little',signed=True)==target-p-2
    diff=mapping[target]-mapping[p]-2
    assert -128<=diff<=127
    out[mapping[p]-base+1]=diff&255
    patches.append(dict(rom_address=p,old=target,new=mapping[target],kind='relative'))
for p in rst:patches.append(dict(rom_address=p,old=0x10,new=bridge,kind='rst-call'))
# RST10 adapter only for native observed printable branch. Preserve AF/HL/DE/BC
# and reproduce SET 2,(IY+9) from ROM2 #3965, calling original Lab27 renderer.
assert raw[2*16384+0x3965:2*16384+0x3969].hex()=='fdcb09d6'
adapter=bytes.fromhex('f5e5d5c5fdcb09d6cd00c7c1d1e1f1c9')
r.joinpath('private').mkdir(exist_ok=True)
(r/'private/frame-relocated.bin').write_bytes(out)
(r/'private/rst10-adapter.bin').write_bytes(adapter)
m={'source_ranges':sections,'source_code_bytes':(0x167a-0x15ff)+(0x16b3-0x1694),'source_table_bytes':24,'frame_address':base,'frame_bytes':len(out),'code_end_exclusive':mapping[0x1761],'reference_checkpoint':mapping[0x1676],'bridge_address':bridge,'bridge_bytes':len(adapter),'save_address':save,'table_address':mapping[0x1761],'patches':patches,'frame_sha256':hashlib.sha256(out).hexdigest(),'bridge_sha256':hashlib.sha256(adapter).hexdigest()}
(r/'placement.json').write_text(json.dumps(m,indent=2)+'\n')
(r/'placement.h').write_text('\n'.join(f'#define {k} 0x{v:x}' for k,v in {'FRAME_START':base,'FRAME_LEN':len(out),'FRAME_CODE_LEN':mapping[0x1761]-base,'FRAME_CHECK':mapping[0x1676],'BRIDGE':bridge,'BRIDGE_LEN':len(adapter),'SAVE':save}.items())+'\n')
print('frame',len(out),'adapter',len(adapter),'reference checkpoint',hex(mapping[0x1676]),'table',hex(mapping[0x1761]))
