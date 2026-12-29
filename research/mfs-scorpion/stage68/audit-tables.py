"""Remove only four structurally demonstrated data false positives.
Linear disassembly remains an incomplete control-flow audit."""
from pathlib import Path
import hashlib,json,re,sys
r=Path(__file__).resolve().parent
b=Path(sys.argv[1]).read_bytes()
d=json.loads((r/'native-layout.json').read_text())
assert len(b)==524288 and hashlib.sha256(b).hexdigest()==d['base_sha256']
rom1=b[0x4000:0x8000];rom2=b[0x8000:0xc000]
# 28B1 is the address field in C=0C, not an instruction entry.
assert rom1[0x2866:0x2869]==bytes.fromhex('218c28')
assert rom1[0x2869:0x2872]==bytes.fromhex('7eb92012f1235e2356')
assert all(rom1[0x288c+i*3]==i for i in range(25)) and rom1[0x28d7]==0xff
assert rom1[0x28b0:0x28b3]==bytes.fromhex('0cf228')
# 1757 belongs to the old BASIC syntax-token stream; table entry 1704
# points at 1755. The interpreter reads byte parameters via HL.
assert rom2[0x17f5:0x17fb]==bytes.fromhex('21dc16094e09')
assert rom2[0x1704]+0x1704==0x1755
assert rom2[0x1800:0x1805]==bytes.fromhex('7e2322745c')
assert rom2[0x1757:0x175a]==bytes.fromhex('dc2206')
# 27E9 is the high-bit-terminated letter t in "Exit".
assert rom2[0x27e6:0x27ea]==b'Exi'+bytes([ord('t')|128])
assert rom2[0x28ae:0x28b1]==bytes.fromhex('11d227')
# 32C2 is low byte of a handler pointer DA35 in a menu record.
assert rom2[0x3307:0x330d]==bytes.fromhex('21bd32cdce3f')
assert rom2[0x32bd:0x32c4]==bytes.fromhex('080dcc3501da35')
assert rom2[0x3fce:0x3fd7]==bytes.fromhex('c5d54623be235e2356')
false={(1,0x28b1):'C=0C -> #28F2, table #288C', (2,0x1757):'syntax-token data, #1704 -> #1755, parser #1800', (2,0x27e9):'final high-bit t of Exit label', (2,0x32c2):'handler pointer DA35, counted menu table #32BD'}
def refs(path):
 bank=0;out=set()
 for line in Path(path).read_text().splitlines():
  m=re.match(r'Bank (\d)',line)
  if m:bank=int(m[1])
  m=re.match(r'^([0-9A-F]{4}) (call|jp) ([0-9A-F]{4})$',line)
  if m:out.add((bank,int(m[1],16),int(m[3],16)))
 return out
old=refs(sys.argv[2]);new=refs(r/'placement-audit.log')
assert set(false)<=set((bn,a) for bn,a,_ in new)
for (bn,a),why in false.items():print(f'ROM{bn} #{a:04X} DATA: {why}')
print('Removed direct candidates:',[(bn,f'{a:04X}->{t:04X}') for bn,a,t in sorted(old-new)])
print('Newly visible direct candidates:',[(bn,f'{a:04X}->{t:04X}') for bn,a,t in sorted(new-old)])
for bank in (1,2):
 raw=[v for v in new if v[0]==bank];remain=[v for v in raw if v[:2] not in false]
 print(f'ROM{bank} raw={len(raw)} proven_data={len(raw)-len(remain)} remaining={len(remain)} (not a proof of reachability)')
 for _,a,t in sorted(remain):print(f'  {a:04X}->{t:04X}')
