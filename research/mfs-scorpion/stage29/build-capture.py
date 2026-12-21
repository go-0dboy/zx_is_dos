from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
root=r.parent/'stage4';src=root/'Xpeccy-0.6.20260820/src/libxpeccy'
s=(r.parent/'stage25/scorp-observer.c').read_text()
idx=s.index('static void trace_out(Computer *c,int port,int val){')
s=s[:idx]+r'''
#include "capture.h"
static LineCapture gc[12],curr;
static unsigned count,active_line,got_highlight,got_frame;
static unsigned short word(Computer*c,int p){return memRd(c->mem,p)+256*memRd(c->mem,(p+1)&65535);}
static void grab(Computer*c,unsigned char*d,int p,int n){for(int i=0;i<n;i++)d[i]=memRd(c->mem,(p+i)&65535);}
static int observe_exec(Computer*c){
 int pc=cpu_get_pc(c->cpu);
 if(phase==12&&!got_highlight){
  xAdr a=mem_get_xadr(c->mem,pc);
  if(a.type==MEM_ROM&&a.abs/16384==5&&pc==0x1676)got_frame=1;
  if(got_frame&&!active_line&&count<12&&a.type==MEM_ROM&&a.abs/16384==5&&(pc==0x1530||pc==0x156c)){
   memset(&curr,0,sizeof curr);
   curr.kind=pc==0x156c;curr.a=c->cpu->regA;curr.f=cpu_get_flag(c->cpu);curr.bc=c->cpu->regBC;curr.de=c->cpu->regDE;curr.hl=c->cpu->regHL;curr.ix=c->cpu->regIX;curr.iy=c->cpu->regIY;curr.sp=cpu_get_sp(c->cpu);curr.ret=word(c,curr.sp);
   curr.table=word(c,0xe9ff);curr.list=word(c,0xea01);curr.end=word(c,0xdd89);curr.dda7=memRd(c->mem,0xdda7);curr.f67d=memRd(c->mem,0xf67d);
   grab(c,curr.ix_before,curr.ix,16);grab(c,curr.iy_before,curr.iy,64);grab(c,curr.list_bytes,curr.list,16);grab(c,curr.table_bytes,curr.table,16);
   grab(c,curr.screen_before,0x4000,6912);grab(c,curr.font,word(c,0xea03),2048);
   active_line=1;
  }
  if(active_line){
   curr.steps++;
   if(a.type==MEM_ROM&&a.abs/16384==2&&pc==0x3851){
    if(curr.glyphs>=64)exit(88);
    unsigned i=memRd(c->mem,c->cpu->regIY+9),j=memRd(c->mem,c->cpu->regIY+0x0e),w=memRd(c->mem,c->cpu->regIX+7);
    curr.flags|=((i&1)?1:0)|((j&2)?2:0)|((memRd(c->mem,0xe022)&0x50)?4:0)|((w&0x30)?8:0)|((c->cpu->regA<0x20)?16:0)|((memRd(c->mem,c->cpu->regIX+10)!=6)?32:0);
    curr.chars[curr.glyphs]=c->cpu->regA;curr.attrs[curr.glyphs++]=memRd(c->mem,c->cpu->regIX+6);
   }
   if(a.type==MEM_ROM&&((a.abs/16384==5&&(pc==0x1530||pc==0x1595||pc==0x28a8||pc==0x28b8))||(a.abs/16384==6&&(pc==0x2564||pc==0x23f3||pc==0x06aa||pc==0x06b0))||(a.abs/16384==2&&(pc==0x34ff||pc==0x35c3))))
    printf("LINE_TRACE case=%u bank=%d PC=%04x A=%02x BC=%04x DE=%04x HL=%04x SP=%04x IX0=%02x\n",count,a.abs/16384,pc,c->cpu->regA,c->cpu->regBC,c->cpu->regDE,c->cpu->regHL,cpu_get_sp(c->cpu),memRd(c->mem,c->cpu->regIX));
  }
 }
 int n=compExec(c);
 if(active_line&&cpu_get_pc(c->cpu)==curr.ret&&cpu_get_sp(c->cpu)==((curr.sp+2)&65535)){
  xAdr a=mem_get_xadr(c->mem,curr.ret);
  if(a.type==MEM_ROM&&a.abs/16384==5){
   curr.post_a=c->cpu->regA;curr.post_f=cpu_get_flag(c->cpu);curr.post_bc=c->cpu->regBC;curr.post_de=c->cpu->regDE;curr.post_hl=c->cpu->regHL;curr.post_sp=cpu_get_sp(c->cpu);
   grab(c,curr.ix_after,curr.ix,16);grab(c,curr.iy_after,curr.iy,64);grab(c,curr.screen_after,0x4000,6912);
   unsigned diff=0;for(int j=0;j<6912;j++)diff+=curr.screen_before[j]!=curr.screen_after[j];
   printf("LINE case=%u kind=%u row=%u col=%u width=%u attr=%02x selected_attr=%02x list=%04x end=%04x table=%04x steps=%u glyphs=%u flags=%u screen_delta=%u\n",count,curr.kind,curr.ix_before[0],curr.ix_before[1],curr.ix_before[11],curr.ix_before[6],curr.ix_before[14],curr.list,curr.end,curr.table,curr.steps,curr.glyphs,curr.flags,diff);
   gc[count++]=curr;active_line=0;got_highlight=curr.kind;
   if(got_highlight){
    FILE*f=fopen("lines.bin","wb");if(!f||fwrite(gc,sizeof curr,count,f)!=count)exit(87);fclose(f);
    printf("LINE_CAPTURE count=%u\n",count);fflush(stdout);
   }
  }
 }
 return n;
}
#define compExec(c) observe_exec(c)
'''+s[idx:]
needle='printf("post_keys PC='
lead,s=s.split('static int scorp_run',1)
assert needle in s
s=s.replace(needle,'if(!got_highlight)return 89;\n    '+needle,1)
(r/'capture.c').write_text(lead+'static int scorp_run'+s)
subprocess.run(['gcc','-std=gnu99','-O1','-DWORDS_LITTLE_ENDIAN','-DHAVEZLIB','-I'+str(src),'-I'+str(src.parent),'-I'+str(r),'-c',str(r/'capture.c'),'-o',str(r/'capture.o')],check=True)
subprocess.run(['gcc','-o',str(r/'capture'),str(r/'capture.o'),*[str(p) for p in (root/'headless/obj').glob('*.o') if p.name!='run.c.o'],'-lm','-ldl','-lz'],check=True)
