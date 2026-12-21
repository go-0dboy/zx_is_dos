"""Add the Lab32 matrix exercise to the verified Lab31 replay harness."""
from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
s=(r.parent/'stage31/replay.c').read_text()
def replace(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
replace('#include "transition.h"','#include "../stage31/transition.h"\n#include "nav.h"')
replace('static int active;','static int active;static unsigned key_reads, nav_phase;')
replace('static int work_read(int a){return ', 'static int work_read(int a){return range(a,NAV_START,NAV_LEN)||range(a,NAV_BUFFER,NAV_BUFFER_LEN)||')
replace('int ok=(m1&&(', 'int ok=(m1&&(range(a,NAV_START,NAV_RECT-NAV_START)||')
replace('int ok=scr||((', 'int ok=scr||((range(a,NAV_BUFFER,NAV_BUFFER_LEN)||')
replace('static void watch_write', '''static int in_window(int k){
 unsigned x=k%32;
 return x>=8&&x<24&&((k>=0x800&&k<0x1000&&(k%256)<192)||(k>=0x1900&&k<0x19c0));
}
static void watch_write''')
replace('writes++;screen_writes+=scr;', 'if(nav_phase&&scr)assert(in_window(a-0x4000));writes++;screen_writes+=scr;')
replace('if(active){fprintf(stderr,"UNEXPECTED IN %04x\\n",p);exit(94);}',
'''if(active){
 if(p!=0xfefe&&p!=0x7ffe&&p!=0xeffe){fprintf(stderr,"UNEXPECTED IN %04x\\n",p);exit(94);}
 key_reads++;
}''')
replace('get_file("transition.bin",transfer,sizeof transfer);',
'''get_file("../stage31/transition.bin",transfer,sizeof transfer);
 unsigned char navigator[NAV_LEN];get_file("nav.bin",navigator,sizeof navigator);''')
replace('copy_in(c,FRAME_START,frame_code,sizeof frame_code);','copy_in(c,NAV_START,navigator,sizeof navigator);copy_in(c,FRAME_START,frame_code,sizeof frame_code);')
replace('cpu_set_pc(c->cpu,FRAME_START);','cpu_set_pc(c->cpu,NAV_START);')
replace(' return 0;\n}',r'''
 assert(key_reads==0);
 putword(c,STACK,NAV_PARENT);
 cpu_set_pc(c->cpu,NAV_ENTER);nav_phase=1;
 active=1;
 comp_kbd_release(c);
 // Reference uses seven separate accepted cursor chords followed by CAPS+SPACE.
 // Enter alone and both cursor keys together cannot trigger an action.
 unsigned char initial[6912];
 for(int i=0;i<6912;i++)initial[i]=memRd(c->mem,0x4000+i);
 const int shifts[]={0,1};
 for(unsigned i=0;i<sizeof shifts/sizeof *shifts;i++){
  comp_kbd_release(c);for(int n=0;n<150;n++)compExec(c);
  if(shifts[i]){c->keyb->map[7]&=~1;c->keyb->map[3]&=~24;}
  else c->keyb->map[1]&=~1;
  for(int n=0;n<1000;n++)compExec(c);
  assert(memRd(c->mem,IX_STATE)==0&&!diff(c,0x4000,initial,6912));
 }
 comp_kbd_release(c);
 puts("GUARD Enter and conflicting cursor chords ignored");
 const char keys[]="vvvv^^^Q";
 const unsigned positions[]={1,2,3,0,3,2,1};
 unsigned char before[6912],expect[6912];
 unsigned count=0,last=0;
 for(unsigned trial=0;trial<sizeof keys-1;trial++){
  for(int n=0;n<150;n++)compExec(c);
  assert(cpu_get_sp(c->cpu)==STACK);
  unsigned before_row=memRd(c->mem,IX_STATE);
  // Press CAPS first, as a person would. No navigation on shift alone.
  c->keyb->map[7]&=~1;
  for(int n=0;n<150;n++)compExec(c);
  assert(memRd(c->mem,IX_STATE)==before_row&&cpu_get_sp(c->cpu)==STACK);
  unsigned old_reads=key_reads;
  int row=keys[trial]=='Q'?0:3;
  int mask=keys[trial]=='Q'?1:keys[trial]=='v'?16:8;
  c->keyb->map[row]&=~mask;
  for(unsigned n=0;n<50000;n++){
    unsigned p=cpu_get_pc(c->cpu);
    if(p==(keys[trial]=='Q'?NAV_CLOSED:NAV_WAIT_RELEASE))break;
    compExec(c);
  }
  assert(cpu_get_pc(c->cpu)==(keys[trial]=='Q'?NAV_CLOSED:NAV_WAIT_RELEASE));
  assert(key_reads>old_reads&&cpu_get_sp(c->cpu)==STACK&&c->p7FFD==6);
  char path[80];snprintf(path,sizeof path,"reference/checkpoint-%02u.scr",15+trial);
  get_file(path,expect,sizeof expect);
  unsigned wd=0,od=0,restore=0,external=0;
  for(int k=0;k<6912;k++){
   unsigned v=memRd(c->mem,0x4000+k);
   int win=in_window(k);
   if(win)wd+=v!=expect[k];else{od+=v!=initial[k];external+=v!=expect[k];}
   if(keys[trial]=='Q')restore+=v!=fr.screen_before[k];
   before[k]=v;
  }
  if(keys[trial]=='Q'){
   printf("EXIT ref_window_diff=%u outside_changed=%u external_ref_diff=%u restored_full_screen_diff=%u stack=%04x\n",wd,od,external,restore,cpu_get_sp(c->cpu));
   assert(!wd&&!od&&!restore);
   compExec(c);
   assert(cpu_get_pc(c->cpu)==NAV_PARENT&&cpu_get_sp(c->cpu)==STACK+2);
   break;
  }
  printf("NAV key=%c row=%u->%u ref_window_diff=%u outside_changed=%u external_ref_diff=%u\n",keys[trial],before_row,memRd(c->mem,IX_STATE),wd,od,external);fflush(stdout);
  assert(memRd(c->mem,IX_STATE)==positions[trial]&&!wd&&!od);
  // Held key must not scroll again or touch the screen.
  for(int n=0;n<20000;n++)compExec(c);
  assert(memRd(c->mem,IX_STATE)==positions[trial]&&cpu_get_sp(c->cpu)==STACK&&!diff(c,0x4000,before,6912));
  comp_kbd_release(c);count++;last=positions[trial];
 }
 assert(count==7&&last==1&&cpu_get_pc(c->cpu)==NAV_PARENT);
 printf("NAV_PASS transitions=%u keyboard_reads=%u exit=1 held_repeat=0 disk_io=0\n",count,key_reads);
 return 0;
}''')
(r/'replay.c').write_text(s)
root=r.parent/'stage4';src=root/'Xpeccy-0.6.20260820/src/libxpeccy'
subprocess.run(['gcc','-std=gnu99','-O1','-DWORDS_LITTLE_ENDIAN','-DHAVEZLIB','-I'+str(src),'-I'+str(src.parent),'-I'+str(r.parent/'stage22'),'-c',str(r/'replay.c'),'-o',str(r/'replay.o')],check=True)
subprocess.run(['gcc','-o',str(r/'replay'),str(r/'replay.o'),*[str(p) for p in (root/'headless/obj').glob('*.o') if p.name!='run.c.o'],'-lm','-ldl','-lz'],check=True)
