"""Trim the preserved Lab48 native-boot harness to focused gap UI scenarios."""
from pathlib import Path
import json
r=Path(__file__).resolve().parent
meta=json.loads((r/'image.json').read_text());m=meta['segments']
(r/'image-layout.h').write_text('static const Chunk chunks[]={\n'+''.join(f'  {{0x{x["address"]:04x}, {x["length"]}, {x["offset"]}, {x["stored_length"]}, {int(x["packed"])}}},\n' for x in m)+'};\n'+f'#define Z80_PAYLOAD_BYTES {meta["boot_payload_bytes"]}\n')

with (r/'image-layout.h').open('a') as h:
 h.write('#define P_LIST_WAIT '+hex(json.loads((r/'helper-symbols.json').read_text())['list_wait'])+'\n')

with (r/'image-layout.h').open('a') as h:
 h.write('#define P_CONTEXT_POLL '+hex(json.loads((r/'context-symbols.json').read_text())['context_poll'])+'\n')

with (r/'image-layout.h').open('a') as h:
 for name,addr in json.loads((r/'dialog-symbols.json').read_text()).items():
  h.write('#define P_DIALOG_'+name.upper()+' '+hex(addr)+'\n')

with (r/'image-layout.h').open('a') as h:
 for name,addr in json.loads((r/'copy-ui-symbols.json').read_text()).items():
  h.write('#define P_WINDOW_'+name.upper()+' '+hex(addr)+'\n')
