"""Combine existing Lab28/Lab29 Scorpion observers in the same execution."""
from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
def read(n):
    s=(r.parent/f'stage{n}/build-capture.py').read_text()
    return s.split("r'''",1)[1].split("'''",1)[0].replace('"capture.h"',f'"../stage{n}/capture.h"')
a=read(28)
b=read(29).replace('observe_exec','lines_exec').replace('static void grab(', 'static void grab_line(').replace('grab(c,','grab_line(c,')
b=b.replace('#define compExec(c) lines_exec(c)','#undef compExec\n#define compExec(c) lines_exec(c)')
b=b.replace('int n=compExec(c);',r'''
 if(phase==12){
  xAdr a=mem_get_xadr(c->mem,pc);
  static int injected;
  if(!frame_active&&!frame_found&&!injected&&pc==0x15ff&&a.type==MEM_ROM&&a.abs/16384==5&&getenv("LAB31_PATTERN")){
   for(unsigned i=0;i<6144;i++)memWr(c->mem,0x4000+i,1+i%255);
   injected=1;
  }
  int bank=a.type==MEM_ROM?a.abs/16384:-1;
  if((bank==5&&(pc==0x1676||pc==0x15ee||pc==0x15f0||pc==0x16bf||pc==0x13d3))||(bank==2&&(pc==0x3907||pc==0x391b||pc==0x3928||pc==0x3851)&&frame_found&&!active_line&&!got_highlight)||(bank==6&&(pc==0x06b0||pc==0x2ba9||pc==0x2bb7))){
   printf("STATE %d:%04x A=%02x F=%02x BC=%04x DE=%04x HL=%04x IX=%04x IY=%04x SP=%04x S=%04x IXDATA=",bank,pc,c->cpu->regA,cpu_get_flag(c->cpu),c->cpu->regBC,c->cpu->regDE,c->cpu->regHL,c->cpu->regIX,c->cpu->regIY,cpu_get_sp(c->cpu),word(c,cpu_get_sp(c->cpu)));
   for(int i=0;i<16;i++)printf("%02x",memRd(c->mem,c->cpu->regIX+i));
   printf(" IYDATA=");
   for(int i=0;i<64;i++)printf("%02x",memRd(c->mem,c->cpu->regIY+i));
   printf(" W=%02x %02x %02x %02x %02x %04x %04x\n",memRd(c->mem,0xe005),memRd(c->mem,0xe022),memRd(c->mem,0xe048),memRd(c->mem,0xe3b3),memRd(c->mem,0xf68c),word(c,0xea01),word(c,0xe3b4));
  }
 }
 int n=compExec(c);
''')
s=(r.parent/'stage25/scorp-observer.c').read_text()
mark='static void trace_out(Computer *c,int port,int val){'
assert s.count(mark)==1
s=s.replace(mark,a+b+mark)
needle='printf("post_keys PC='
assert needle in s
lead,tail=s.rsplit(needle,1)
s=lead+'if(!frame_found||!got_highlight||count!=5)return 89;\n    '+needle+tail
(r/'reference.c').write_text(s)
root=r.parent/'stage4'; src=root/'Xpeccy-0.6.20260820/src/libxpeccy'
subprocess.run(['gcc','-std=gnu99','-O1','-DWORDS_LITTLE_ENDIAN','-DHAVEZLIB','-I'+str(src),'-I'+str(src.parent),'-c',str(r/'reference.c'),'-o',str(r/'reference.o')],check=True)
subprocess.run(['gcc','-o',str(r/'reference'),str(r/'reference.o'),*[str(p) for p in (root/'headless/obj').glob('*.o') if p.name!='run.c.o'],'-lm','-ldl','-lz'],check=True)
