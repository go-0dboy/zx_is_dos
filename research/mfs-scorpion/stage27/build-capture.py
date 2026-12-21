from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
root=r.parent/'stage4';src=root/'Xpeccy-0.6.20260820/src/libxpeccy'
s=(r.parent/'stage25/scorp-observer.c').read_text()
idx=s.index('static void trace_out(Computer *c,int port,int val){')
s=s[:idx]+r'''
#include "capture.h"
static GlyphCapture gc[4],curr;
static unsigned char letters[]="Copy";
static unsigned matched=0,active_glyph=0,got_word=0,glyph_total=0;
static unsigned short getword(Computer*c,int p){return memRd(c->mem,p)+256*memRd(c->mem,(p+1)&65535);}
static void grab(Computer*c,unsigned char*d,int p,int n){for(int i=0;i<n;i++)d[i]=memRd(c->mem,(p+i)&65535);}
static int observe_exec(Computer*c){
 if(phase==12&&!got_word){
  int pc=cpu_get_pc(c->cpu);
  if(!active_glyph&&pc==0x3851){
   xAdr a=mem_get_xadr(c->mem,pc);
   if(a.type==MEM_ROM&&a.abs/16384==2){
    unsigned ch=c->cpu->regA;
    glyph_total++;
    if(ch!=letters[matched])matched=0;
    if(ch==letters[matched]){
     memset(&curr,0,sizeof curr);curr.a=ch;curr.f=cpu_get_flag(c->cpu);
     curr.bc=c->cpu->regBC;curr.de=c->cpu->regDE;curr.hl=c->cpu->regHL;curr.ix=c->cpu->regIX;curr.iy=c->cpu->regIY;curr.sp=cpu_get_sp(c->cpu);curr.ret=getword(c,curr.sp);curr.font=getword(c,0xea03);
     grab(c,curr.ix_before,curr.ix,16);grab(c,curr.iy_before,curr.iy,16);
     grab(c,curr.screen_before,0x4000,6912);grab(c,curr.font_bytes,curr.font,2048);
     active_glyph=1;
    }
   }
  }
  if(active_glyph)curr.steps++;
 }
 int n=compExec(c);
 if(active_glyph&&cpu_get_pc(c->cpu)==curr.ret&&cpu_get_sp(c->cpu)==((curr.sp+2)&65535)){
  curr.post_a=c->cpu->regA;curr.post_f=cpu_get_flag(c->cpu);curr.post_bc=c->cpu->regBC;curr.post_de=c->cpu->regDE;curr.post_hl=c->cpu->regHL;
  grab(c,curr.ix_after,curr.ix,16);grab(c,curr.iy_after,curr.iy,16);grab(c,curr.screen_after,0x4000,6912);
  gc[matched++]=curr;active_glyph=0;
  if(matched==4){
   FILE*f=fopen("glyphs.bin","wb");if(!f)exit(87);
   if(fwrite(gc,sizeof curr,4,f)!=4)exit(87);fclose(f);
   got_word=1;
   for(int j=0;j<4;j++){
    GlyphCapture*g=&gc[j];int diff=0;for(int k=0;k<6912;k++)diff+=g->screen_before[k]!=g->screen_after[k];
    printf("GLYPH %c A=%02x IX=%04x IY=%04x font=%04x width=%u row=%u col=%u ret=%04x steps=%u screen_delta=%d\n",g->a,g->a,g->ix,g->iy,g->font,g->ix_before[10],g->ix_before[0],g->ix_before[1],g->ret,g->steps,diff);
   }fflush(stdout);
  }
 }
 return n;
}
#define compExec(c) observe_exec(c)
'''+s[idx:]
# A failed to capture is a failed test, not inferred success.
needle='printf("post_keys PC='
assert needle in s
lead,s=s.split('static int scorp_run',1)
s=s.replace(needle,'printf("GLYPH_CAPTURE total=%u matched=%u found=%u\\n",glyph_total,matched,got_word);if(!got_word)return 88;\n    '+needle,1)
(r/'capture.c').write_text(lead+'static int scorp_run'+s)
subprocess.run(['gcc','-std=gnu99','-O1','-DWORDS_LITTLE_ENDIAN','-DHAVEZLIB','-I'+str(src),'-I'+str(src.parent),'-I'+str(r),'-c',str(r/'capture.c'),'-o',str(r/'capture.o')],check=True)
subprocess.run(['gcc','-o',str(r/'capture'),str(r/'capture.o'),*[str(p) for p in (root/'headless/obj').glob('*.o') if p.name!='run.c.o'],'-lm','-ldl','-lz'],check=True)
