"""Extract and locally relocate the original font decoder for the Z80 test."""
import hashlib
from pathlib import Path
r=Path(__file__).resolve().parent
raw=(r.parent/'stage25/private/ProfRomZS256_v4n.rom').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='307e1099f34a8ad32bb21dc396d03070e7f2b4b67dbb7c9d24b91801992c6d45'
bank=raw[4*16384:5*16384]
stream=bank[0x573:0x983];code=bytearray(bank[0xb2f:0xb73])
assert len(stream)==1040 and len(code)==68
for pc,op,t in [(0xb36,0xcd,0xb64),(0xb3e,0xcd,0xb64),(0xb4e,0xcd,0xb65),(0xb5e,0xd4,0xb6c)]:
 p=pc-0xb2f
 assert code[p:p+3]==bytes([op])+t.to_bytes(2,'little')
 code[p+1:p+3]=(0xdc10+t-0xb2f).to_bytes(2,'little')
(r/'packed-font.bin').write_bytes(stream+code)
