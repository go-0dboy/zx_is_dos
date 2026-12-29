from pathlib import Path
import json
r=Path(__file__).resolve().parent
s=(r/'creator.asm').read_text()
from assembler import assemble
code,labels=assemble(s,0x4000)
creator=code[:labels['local_end']-0x4000]
assert len(creator)<=0x700
assert code[0x5400:]==(r/'base-common.bin').read_bytes()
(r/'creator.bin').write_bytes(creator)
(r/'symbols.json').write_text(json.dumps(labels,indent=2))
# Resolve external helper symbols from exact generated manager.
helper=(r/'helper.asm').read_text()
for k,v in labels.items():helper=helper.replace('@'+k+'@',f'${v:04x}')
extra,ext=assemble((r/'menu-extra.asm').read_text(),0xbf93)
helper=helper.replace('@verify_result@',f"${ext['verify_result']:04x}")
data,syms=assemble(helper,0xbd00)
assert len(data)<=0x2d0, len(data)
(r/'helper.bin').write_bytes(data);(r/'helper-symbols.json').write_text(json.dumps(syms,indent=2))
print('manager',len(creator),'helper',len(data))
