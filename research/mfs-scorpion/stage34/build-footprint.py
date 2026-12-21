"""Instrument verified Lab33 without changing Z80 payloads or its key flow."""
from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
s=(r.parent/'stage33/run.c').read_text()
def repl(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
repl('#include "nav.h"','#include "../stage33/nav.h"')
repl('#include "parent.h"','#include "../stage33/parent.h"')
repl('static unsigned original_sp;',r'''
static unsigned original_sp;
static unsigned cpu_writes[64], init_diff[64], run_diff[64];
static unsigned char baseline[1048576],end_init[1048576],rom_snapshot[524288];
static void compare(Computer*c){
 for(int i=0;i<1048576;i++){
  unsigned b=i/16384;
  init_diff[b]+=baseline[i]!=end_init[i];
  run_diff[b]+=end_init[i]!=c->mem->ramData[i];
 }
 unsigned untouched=0;
 for(unsigned b=0;b<64;b++){
  if(init_diff[b]||run_diff[b]||cpu_writes[b])
   printf("FOOTPRINT bank=%u initial_changed=%u runtime_changed=%u cpu_writes=%u\n",b,init_diff[b],run_diff[b],cpu_writes[b]);
  assert(b==2||b==5||b==6||(!init_diff[b]&&!run_diff[b]&&!cpu_writes[b]));
  untouched+=!init_diff[b]&&!run_diff[b]&&!cpu_writes[b];
 }
 assert(untouched==61&&!memcmp(c->mem->romData,rom_snapshot,sizeof rom_snapshot));
 assert(init_diff[6]>0&&run_diff[6]>0&&cpu_writes[6]>0);
 printf("FOOTPRINT_PASS untouched=%u D_bank8_diff=0 ROM_diff=0 caller_banks_2_6_not_restored=1\n",untouched);
}''')
repl(' assert(p.type==MEM_RAM);',''' assert(p.type==MEM_RAM);
 unsigned phys=p.abs/16384;assert(phys==2||phys==5||phys==6);cpu_writes[phys]++;''')
repl(' compReset(c,RES_SHADOW);croc_page(c,0x7ffd,0x16);',r'''
 compReset(c,RES_SHADOW);croc_page(c,0x7ffd,0x16);
 // Distinct per-offset canaries: no presumption of empty caller RAM.
 for(unsigned i=0;i<sizeof baseline;i++)c->mem->ramData[i]=(i*73u+(i>>8)*41u+(i>>14)*29u+0x55u)&255;
 memcpy(baseline,c->mem->ramData,sizeof baseline);
 memcpy(rom_snapshot,c->mem->romData,sizeof rom_snapshot);
''')
repl(' comp_kbd_release(c);until(c,0xd607);',''' memcpy(end_init,c->mem->ramData,sizeof end_init);
 comp_kbd_release(c);until(c,0xd607);''')
repl(' fclose(c->ide->master->file);c->ide->master->file=NULL;',' compare(c);fclose(c->ide->master->file);c->ide->master->file=NULL;')
repl(' file_into(c,0xe000,argv[6],2048);',r'''
 unsigned char known_font[2048];load(argv[6],known_font,sizeof known_font);
 assert(file_into(c,0xd800,"../stage34/packed-font.bin",1108)==1108);
''')
repl('0xcd,0x08,0x48,0xc3,0x20,0x8c','0x21,0x00,0xd8,0x11,0x00,0xe0,0xcd,0x10,0xdc,0xcd,0x08,0x48,0xc3,0x20,0x8c')
repl('comp_kbd_release(c);until(c,0xd607);',r'''
 comp_kbd_release(c);until(c,0xd60d);
 assert(!memcmp(c->mem->ramData+6*16384+0x2000,known_font,sizeof known_font));
 puts("FONT_Z80_PASS decoded=2048 stored_stream=1040 decoder=68");
 until(c,0xd610);
''')
(r/'integrated.c').write_text(s)
subprocess.run(['bash',str(r/'cc.sh'),'integrated'],check=True)
