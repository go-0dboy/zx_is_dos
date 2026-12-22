"""Trim the preserved Lab48 native-boot harness to focused gap UI scenarios."""
from pathlib import Path
import json
r=Path(__file__).resolve().parent
s=(r.parent/'stage48/boot.c').read_text()
s=s.replace('#include "../stage33/nav.h"\n','').replace('#include "parent.h"\n','').replace('#include "image-layout.h"\n','''#include "image-layout.h"
#define P_KEY_POLL 0x8e01
#define P_CREATE_PROMPT 0xa806
#define P_CREATE_TYPE 0xa813
#define P_CREATE_CONFIRM 0xa92c
#define P_UI_RESULT 0xaa4f
#define P_CREATE_FOUND 0xaa05
''')
s=s.replace('static int copy_mode,','static int reached_list,reached_confirm,reached_error,gap_mode,copy_mode,')
s=s.replace(' int pc=cpu_get_pc(c->cpu);',' int pc=cpu_get_pc(c->cpu);if(pc==0xbe83)reached_list=1;if(pc==P_CREATE_CONFIRM)reached_confirm=1;if(pc==0xa94c)reached_error=1;',1)
# Keep only the Lab48 check of exact expected write LBA.
start=s.index('   assert(booted&&allow_write');end=s.index('\n',start)
s=s[:start]+'''   assert(booted&&allow_write&&ata_write==0&&(d->reg.head&HDF_LBA)&&!(d->reg.head&HDF_DRV)&&d->reg.count==1&&lba==32&&data_out==0);'''+s[end:]
start=s.index(' if(copy_mode&&pc==P_COPY_RETURN)');end=s.index('\n',start);s=s[:start]+s[end:]
start=s.index(' if(booted&&pc==0x4808');end=s.index(' if(booted&&pc==0&&rom2',start);s=s[:start]+s[end:]
s=s.replace('int writable=(copy_import||!strcmp(argv[5],"copy-stale")||manage_mode||!strcmp(argv[5],"create-flow")||!strcmp(argv[5],"create-zero"));','int writable=1;')
start=s.index(' until(c,(!strcmp(argv[5],"valid")');end=s.index(' // Verify both loaded copy modules',start)
s=s[:start]+''' until(c,P_KEY_POLL,16000000);step(c);
 assert(booted&&memRd(c->mem,0x8c00)==0xa5);shot(c,"browser.scr");
 tap(c,7,3,0,P_CREATE_PROMPT);until(c,P_CREATE_TYPE,2000000);tick(c,1000);shot(c,"create.scr");
 keyline(c,6,4,0); // G
 keyline(c,4,0,0); // 1
 keyline(c,0,3,0);keyline(c,5,2,0);keyline(c,5,1,0); // new
 keyline(c,1,0,0);
 if(!reached_list)until(c,0xbe83,20000000);tick(c,1000);shot(c,"ranges.scr");
 if(!strcmp(argv[5],"list-cancel")||!strcmp(argv[5],"list-empty")){
  assert(memRd(c->mem,0x8200)==(!strcmp(argv[5],"list-empty")?0:2)&&!ata_write);
  keyline(c,5,0,0);until(c,P_KEY_POLL,20000000);assert(!ata_write);
 }else if(!strcmp(argv[5],"page-cancel")){
  assert(memRd(c->mem,0x8200)==6&&!ata_write);
  keyline(c,0,3,0);assert(memRd(c->mem,0x8201)==4);shot(c,"ranges-page2.scr");
  keyline(c,2,0,0);assert(memRd(c->mem,0x8201)==0);
  keyline(c,0,3,0);assert(memRd(c->mem,0x8201)==4);
  keyline(c,4,0,0);
  if(!reached_confirm)until(c,P_CREATE_CONFIRM,20000000);tick(c,1000);
  assert(memRd(c->mem,P_UI_RESULT)==0xa6&&!ata_write);
  assert(memRd(c->mem,0xaa50)==0&&memRd(c->mem,0xaa51)==22&&memRd(c->mem,0xaa54)==0&&memRd(c->mem,0xaa55)==24);
  keyline(c,5,0,0);until(c,P_KEY_POLL,20000000);assert(!ata_write);
 }else{
 assert(memRd(c->mem,0x8200)==2&&!ata_write);
 keyline(c,4,1,0); // 2nd range
 if(!reached_confirm)until(c,P_CREATE_CONFIRM,20000000);tick(c,1000);shot(c,"preview.scr");
 assert(memRd(c->mem,P_UI_RESULT)==0xa6&&!ata_write);
 assert(memRd(c->mem,0xaa50)==3&&memRd(c->mem,0xaa51)==11&&memRd(c->mem,0xaa54)==3&&memRd(c->mem,0xaa55)==13);
 if(!strcmp(argv[5],"gap-cancel")){
  keyline(c,5,0,0);until(c,P_KEY_POLL,20000000);assert(!ata_write);
 }else if(!strcmp(argv[5],"gap-stale")){
  // Change only the predecessor's extent on the independent test fixture.
  FILE*f=c->ide->master->file;assert(fseek(f,33*512+16+6,SEEK_SET)==0&&fputc(1,f)!=EOF&&fputc(2,f)!=EOF&&!fflush(f));
  keyline(c,2,4,0);if(!reached_error)until(c,0xa94c,2000000);tick(c,1000);
  assert(memRd(c->mem,P_UI_RESULT)==0xe4&&!ata_write);
  keyline(c,5,0,0);until(c,P_KEY_POLL,20000000);
 }else if(!strcmp(argv[5],"gap-then-append")){
  keyline(c,5,0,0);until(c,P_KEY_POLL,20000000);assert(!ata_write);
  reached_confirm=0;tap(c,7,3,0,P_CREATE_PROMPT);until(c,P_CREATE_TYPE,2000000);tick(c,1000);
  keyline(c,2,2,0);keyline(c,4,0,0); // I, 1
  keyline(c,0,3,0);keyline(c,5,2,0);keyline(c,5,1,0);keyline(c,1,0,0);
  if(!reached_confirm)until(c,P_CREATE_CONFIRM,20000000);tick(c,1000);
  assert(memRd(c->mem,P_UI_RESULT)==0xa6&&!ata_write);
  assert(memRd(c->mem,0xaa50)==160&&memRd(c->mem,0xaa51)==17&&memRd(c->mem,0xaa54)==160&&memRd(c->mem,0xaa55)==19);
  keyline(c,5,0,0);until(c,P_KEY_POLL,20000000);
 }else{
  allow_write=1;keyline(c,2,4,0);until(c,P_KEY_POLL,20000000);
  assert(memRd(c->mem,P_UI_RESULT)==0xa5&&ata_write==1&&data_out==512);
  allow_write=0;shot(c,"created.scr");
 }
 }
'''+s[end:]
(r/'ui-run.c').write_text(s)
meta=json.loads((r/'image.json').read_text());m=meta['segments']
(r/'image-layout.h').write_text('static const Chunk chunks[]={\n'+''.join(f'  {{0x{x["address"]:04x}, {x["length"]}, {x["offset"]}, {x["stored_length"]}, {int(x["packed"])}}},\n' for x in m)+'};\n'+f'#define Z80_PAYLOAD_BYTES {meta["boot_payload_bytes"]}\n')
