"""Conservative linear disassembly audit: direct branches, not proven reachability."""
from pathlib import Path
import json,re
r=Path(__file__).resolve().parent
m=json.loads((r/'placement.json').read_text())
regions=m['regions'][:3]
def replaced(i):return any(a<=i<b for a,b in regions)
refs=[]
for line in (r/'bank2.dis').read_text().splitlines():
 k=re.fullmatch(r'([0-9a-f]{4}) (call|jp) (?:[a-z]+,)?#([0-9A-Fa-f]{4})',line)
 if k and not replaced(int(k[1],16)) and replaced(int(k[3],16)):refs.append(line)
assert len(refs)==22
raw=(r/'../stage11/target.rom').read_bytes()[0x8000:0xc000]
vectors=[]
for a in range(0x11b,0x12d,3):
 assert raw[a]==0xc3
 target=int.from_bytes(raw[a+1:a+3],'little')
 assert replaced(target)
 vectors.append({'offset':a,'target':target})
report={'direct_branch_candidates':refs,'confirmed_jump_table_bytes':vectors,'limitations':'Linear decoding may interpret data as instructions; indirect and relative branches not covered. No claim of full safety. Other ROM pages may contain same CPU addresses but are different physical pages.'}
(r/'direct-refs.txt').write_text('\n'.join(refs)+'\n')
(r/'audit.json').write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report,indent=2))
