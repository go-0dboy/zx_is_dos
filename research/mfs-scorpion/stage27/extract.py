"""Extract only the original ROM2 glyph routine and helpers locally, relocate five CALLs."""
from pathlib import Path
import hashlib,json
r=Path(__file__).resolve().parent
raw=(r.parent/'stage25/private/ProfRomZS256_v4n.rom').read_bytes()
assert len(raw)==262144 and hashlib.sha256(raw).hexdigest()=='307e1099f34a8ad32bb21dc396d03070e7f2b4b67dbb7c9d24b91801992c6d45'
src=raw[2*16384:3*16384]
ranges=[(0x3851,0x3904),(0x3993,0x39e2)]
base=0xc700
data=bytearray();map_={}
for lo,hi in ranges:
    for p in range(lo,hi):
        map_[p]=base+len(data);data.append(src[p])
assert len(data)==258
patches=[]
for p,target in [(0x3864,0x39b3),(0x3898,0x3993),(0x3993,0x39d0),(0x39b3,0x39d0),(0x39c1,0x39d0)]:
    assert src[p:p+3]==bytes([0xcd,target&255,target>>8])
    i=map_[p]-base
    new=map_[target]
    data[i+1:i+3]=new.to_bytes(2,'little')
    patches.append(dict(rom_call=p,ram_call=map_[p],rom_target=target,ram_target=new))
assert src[0x3857:0x385b]==bytes.fromhex('ed5b03ea')
# Do not change original ROM or distribute extracted bytes.
(r/'private/glyph-relocated.bin').write_bytes(data)
m={'source_ranges':ranges,'destination':[base,base+len(data)],'bytes':len(data),'call_relocations':patches,'source_sha256':hashlib.sha256(b''.join(src[a:b] for a,b in ranges)).hexdigest(),'relocated_sha256':hashlib.sha256(data).hexdigest(),'font_pointer_address':0xea03}
(r/'relocation.json').write_text(json.dumps(m,indent=2)+'\n')
print(m)
