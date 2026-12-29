"""Audit ROM1 #1F00..#1F15 as padding; not a proof of indirect reachability."""
from pathlib import Path
import re,sys
r=Path(sys.argv[1]).read_bytes()[0x4000:0x8000]
a,e=0x1f00,0x1f16
assert r[a:e]==b'\xff'*22
assert r[a-4:a]==bytes.fromhex('281d1816') # JR Z,#1F1B / JR #1F16
assert r[e:e+5]==bytes.fromhex('3e8032da5c')
refs=[(i,int.from_bytes(r[i:i+2],'little')) for i in range(len(r)-1) if a<=int.from_bytes(r[i:i+2],'little')<e]
assert refs==[(0x19fe,0x1f05),(0x366b,0x1f00),(0x366f,0x1f04),(0x3673,0x1f04),(0x3677,0x1f04)],refs
assert r[0x19fe:0x1a01]==bytes.fromhex('051fc9')
assert all(r[i:i+2]==bytes.fromhex('041f') for i in (0x366f,0x3673,0x3677))
assert r[0x366a:0x366d]==bytes.fromhex('06001f')
for s in Path(sys.argv[2]).read_text().splitlines():
 m=re.match(r'([0-9a-f]{4})\s+(?:jp|jr|djnz|call)\s+(?:[a-z]+,)?#([0-9a-f]{4})\b',s,re.I)
 if m:assert not a<=int(m[2],16)<e,s
print('ROM1 #1F00..#1F15: 22 FF; explicit jumps around gap; no linear direct branches into gap.')
print('All 5 little-endian address-like pairs are instruction bytes (DEC B/RRA, LD B,0/RRA, INC B/RRA).')
assert r[0x10b8:0x10bb]==bytes.fromhex('3aa017')
print('Separate FF gap #1788..#17A4 not used: contains real data read #10B8 -> #17A0.')
