from pathlib import Path
import json
from assembler import assemble
from ram_layout import ADDR
r=Path(__file__).resolve().parent
(r/"ram-layout.h").write_text("".join(f"#define P_{k.upper()} 0x{v:04x}\n" for k,v in ADDR.items()))
# The browser continues to call these fixed entry points; exact ABI preserved.
common,common_labels=assemble((r/'common.asm').read_text(),0x9400)
# All pre-existing browser ABI entry points and variables retain addresses.
legacy=bytes.fromhex(json.loads((r/'segments.json').read_text())['9400'])
assert len(legacy)==476 and len(common)<=0x400
assert common[:common_labels['ata_complete_setup']-0x9400]==legacy[:common_labels['ata_complete_setup']-0x9400]
assert common_labels['ata_dest']==38361 and common_labels['ata_cmd']==38363
(r/'base-common.bin').unlink()
(r/'base-common.bin').write_bytes(common)
scratch={'scan_ptr':0x4740,'remaining':0x4742,'entry_type':0x4743,'found':0x4744,'chosen_start':0x4745,'chosen_end':0x4749}
shared,shared_labels=assemble((r/'shared.asm').read_text(),ADDR["shared_base"],{**common_labels,**scratch,**ADDR})
assert len(shared)<=ADDR["menu_base"]-ADDR["shared_base"]
(r/'shared.bin').write_bytes(shared)
(r/'shared-symbols.json').write_text(json.dumps(shared_labels,indent=2))
creator,labels=assemble((r/'creator.asm').read_text(),0x4000,shared_labels)
assert len(creator)<=0x700 and labels['local_end']==0x4000+len(creator)
(r/'creator.bin').write_bytes(creator)
(r/'symbols.json').write_text(json.dumps(labels,indent=2))
helper=(r/'helper.asm').read_text()
for k,v in labels.items():helper=helper.replace('@'+k+'@',f'${v:04x}')
extra,ext=assemble((r/'menu-extra.asm').read_text(),ADDR["extra_base"],ADDR)
helper=helper.replace('@verify_result@',f"${ext['verify_result']:04x}")
data,syms=assemble(helper,ADDR["helper_base"],ADDR)
assert len(data)<=ADDR["extra_base"]-ADDR["helper_base"]
(r/'helper.bin').write_bytes(data)
(r/'helper-symbols.json').write_text(json.dumps(syms,indent=2))
print('creator',len(creator),'shared',len(shared),'common',len(common),'helper',len(data))
