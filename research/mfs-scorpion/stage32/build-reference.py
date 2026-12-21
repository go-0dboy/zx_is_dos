"""Observe original ROM5 menu input and capture each settled screen."""
from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
s=(r.parent/'stage25/scorp-observer.c').read_text()
mark='static void trace_out(Computer *c,int port,int val){'
s=s.replace(mark,r'''
static int menu_trace(Computer*c){
 int pc=cpu_get_pc(c->cpu);
 if(phase>=12){
  xAdr a=mem_get_xadr(c->mem,pc);
  if(a.type==MEM_ROM&&a.abs/16384==5&&
     ((pc>=0x13d3&&pc<0x14fd)||pc==0x1530||pc==0x156c||pc==0x157e||pc==0x158a||pc==0x177d||pc==0x1790)){
   printf("NAV phase=%d pc=%04x A=%02x F=%02x BC=%04x DE=%04x HL=%04x IX=%04x ix0=%u SP=%04x\n",
    phase,pc,c->cpu->regA,cpu_get_flag(c->cpu),c->cpu->regBC,c->cpu->regDE,c->cpu->regHL,c->cpu->regIX,memRd(c->mem,c->cpu->regIX),cpu_get_sp(c->cpu));
  }
 }
 return compExec(c);
}
#define compExec(c) menu_trace(c)
'''+mark,1)
a=s.index('static int scorp_run')
s=s[:a]+s[a:].replace("            if(*k=='X'){", "            if(*k=='Q'){row=0;mask=1;c->keyb->map[7]&=~1;}\n            if(*k=='X'){",1)
needle="            if(getenv(\"SC25_MENU\"))menu_checkpoint(c,step,*k);"
assert needle in s[a:]
s=s[:a]+s[a:].replace(needle,r'''
            if(step>=13){
                char p[40];snprintf(p,sizeof p,"checkpoint-%02d.scr",step);
                FILE *f=fopen(p,"wb");if(!f)exit(87);
                for(int i=0;i<6912;i++)fputc(memRd(c->mem,0x4000+i),f);
                if(fclose(f))exit(88);
                printf("CAPTURE step=%d key=%c IX=%04x row=%u\n",step,*k,c->cpu->regIX,memRd(c->mem,c->cpu->regIX));
            }
'''+needle,1)
(r/'observer.c').write_text(s)
root=r.parent/'stage4';src=root/'Xpeccy-0.6.20260820/src/libxpeccy'
subprocess.run(['gcc','-std=gnu99','-O1','-DWORDS_LITTLE_ENDIAN','-DHAVEZLIB','-I'+str(src),'-I'+str(src.parent),'-c',str(r/'observer.c'),'-o',str(r/'observer.o')],check=True)
subprocess.run(['gcc','-o',str(r/'observer'),str(r/'observer.o'),*[str(p) for p in (root/'headless/obj').glob('*.o') if p.name!='run.c.o'],'-lm','-ldl','-lz'],check=True)
