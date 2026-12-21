"""Check concrete bytes of the remaining Lab22 ROM2 candidates."""
from pathlib import Path
import hashlib,json
r=Path(__file__).resolve().parent
rom=(r.parent/'stage11/target.rom').read_bytes()
assert hashlib.sha256(rom).hexdigest()=='5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93'
b=rom[32768:49152]
def at(a,h):assert b[a:a+len(bytes.fromhex(h))]==bytes.fromhex(h),(hex(a),h)
# A4 branch to command descriptor, 0E selects table entry 18C3 -> 18C8;
# handler reads the next little-endian word and pushes it for RET.
# Exact branch from disassembly (JR Z,1800 offset 0x0f).
at(0x17ea,'21ac17fea4280f')
at(0x17ac,'0e1723')
assert 0x18c3+b[0x18c3]==0x18c8
at(0x18cd,'2a745c4e2346ebc5c9')
at(0x2333,'c38509')
at(0x0985,'f3c5')
at(0x3594,'53504543545255cd504c41d9')
# False linear decode: 08 records of key, 16-bit address.
at(0x3307,'21bd32cdce3f')
assert b[0x32bd]==8
table=[{'address':hex(p),'key':hex(b[p]),'target':hex(int.from_bytes(b[p+1:p+3],'little'))} for p in range(0x32be,0x32d6,3)]
assert table[1]=={'address':'0x32c1','key':'0x1','target':'0x35da'}
at(0x32c2,'da3512')
old=json.loads((r.parent/'stage22/audit.json').read_text())['layouts']['split']['direct_candidates']
regions=json.loads((r/'rom-placement.json').read_text())['regions']
genuine=[]
for line in old:
    if line.startswith('32c2 '):continue
    a=int(line.split()[0],16);t=int(line.rsplit('#',1)[1],16)
    assert int.from_bytes(b[a+1:a+3],'little')==t
    assert any(lo<=t<hi for lo,hi in regions)
    genuine.append(line)
result={'play_static_path':['token A4','17EA: descriptor pointer #17AC','17AC: parser code 0E then #2317','18C3: offset 05 -> #18C8','18CD..18D5: read target and RET','2317..2333: original handler','2333 JP #0985'],'play_token_text':'#359C PLA D9, immediately after SPECTRUM','table_32bd':table,'false_positive':'#32C2 is the low byte of #35DA, record starting #32C1. #3307 passes table #32BD to #3FCE.','remaining_static_candidates':genuine,'dynamic_execution_not_proven':True}
(r/'audit-remaining.json').write_text(json.dumps(result,indent=2)+'\n')
print('Remaining genuine static references:',len(genuine))
