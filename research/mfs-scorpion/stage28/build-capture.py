from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
root=r.parent/'stage4';src=root/'Xpeccy-0.6.20260820/src/libxpeccy'
s=(r.parent/'stage25/scorp-observer.c').read_text()
idx=s.index('static void trace_out(Computer *c,int port,int val){')
s=s[:idx]+r'''
#include "capture.h"
static FrameCapture frame;
static int frame_active,frame_found,highlight_active,highlight_found;
static unsigned hi_sp,hi_ret,hi_steps,hi_glyphs,hi_attr,hi_target,hi_banks,hi_diff;
static unsigned char hi_before[6912];
static unsigned short getword(Computer*c,int p){return memRd(c->mem,p)+256*memRd(c->mem,(p+1)&65535);}
static void grab(Computer*c,unsigned char*d,int p,int n){for(int i=0;i<n;i++)d[i]=memRd(c->mem,(p+i)&65535);}
static int observe_exec(Computer*c){
 int pc=cpu_get_pc(c->cpu);
 if(phase==12){
  if(!frame_found&&!frame_active&&pc==0x15ff){
   xAdr a=mem_get_xadr(c->mem,pc);
   if(a.type==MEM_ROM&&a.abs/16384==5){
    frame.a=c->cpu->regA;frame.f=cpu_get_flag(c->cpu);frame.bc=c->cpu->regBC;frame.de=c->cpu->regDE;frame.hl=c->cpu->regHL;frame.ix=c->cpu->regIX;frame.iy=c->cpu->regIY;frame.sp=cpu_get_sp(c->cpu);
    grab(c,frame.ix_before,frame.ix,16);grab(c,frame.iy_before,frame.iy,64);grab(c,frame.saved_before,0xf63b,14);grab(c,frame.screen_before,0x4000,6912);grab(c,frame.font,getword(c,0xea03),2048);
    frame_active=1;frame.renderer_flags=0;
   }
  }
  if(frame_active){
   frame.steps++;
   if(pc==0x3851){xAdr a=mem_get_xadr(c->mem,pc);if(a.type==MEM_ROM&&a.abs/16384==2){
    frame.glyphs++;
    unsigned i=memRd(c->mem,c->cpu->regIY+9),j=memRd(c->mem,c->cpu->regIY+0x0e),w=memRd(c->mem,c->cpu->regIX+7);
    // flags mark deviations from simple glyph branch (cursor enabled, control flags, non-printable, unexpected width).
    frame.renderer_flags|=((i&1)?1:0)|((j&2)?2:0)|((memRd(c->mem,0xe022)&0x50)?4:0)|((w&0x30)?8:0)|((c->cpu->regA<0x20)?16:0)|((memRd(c->mem,c->cpu->regIX+10)!=8)?32:0);
   }}
  }
  if(frame_found&&!highlight_found&&!highlight_active&&pc==0x156c){
   xAdr a=mem_get_xadr(c->mem,pc);
   if(a.type==MEM_ROM&&a.abs/16384==5){
    hi_sp=cpu_get_sp(c->cpu);hi_ret=getword(c,hi_sp);hi_attr=memRd(c->mem,c->cpu->regIX+6);hi_target=memRd(c->mem,c->cpu->regIX+14);grab(c,hi_before,0x4000,6912);highlight_active=1;
   }
  }
  if(highlight_active){
   hi_steps++;xAdr a=mem_get_xadr(c->mem,pc);if(a.type==MEM_ROM&&a.abs/16384<16)hi_banks|=1u<<(a.abs/16384);if(pc==0x3851&&a.type==MEM_ROM&&a.abs/16384==2)hi_glyphs++;
  }
 }
 int n=compExec(c);
 if(frame_active&&cpu_get_pc(c->cpu)==0x1676&&cpu_get_sp(c->cpu)==frame.sp){
  xAdr a=mem_get_xadr(c->mem,0x1676);
  if(a.type==MEM_ROM&&a.abs/16384==5){
   frame.post_a=c->cpu->regA;frame.post_f=cpu_get_flag(c->cpu);frame.post_bc=c->cpu->regBC;frame.post_de=c->cpu->regDE;frame.post_hl=c->cpu->regHL;frame.post_sp=cpu_get_sp(c->cpu);
   grab(c,frame.ix_after,frame.ix,16);grab(c,frame.iy_after,frame.iy,64);grab(c,frame.saved_after,0xf63b,14);grab(c,frame.screen_after,0x4000,6912);
   FILE*f=fopen("frame.bin","wb");if(!f||fwrite(&frame,sizeof frame,1,f)!=1)exit(87);fclose(f);
   unsigned diff=0;for(int j=0;j<6912;j++)diff+=frame.screen_before[j]!=frame.screen_after[j];
   printf("FRAME IX=%04x IY=%04x style=%02x row=%u col=%u rows=%u cols=%u attr=%02x glyphs=%u steps=%u flags=%u screen_delta=%u SP=%04x\n",frame.ix,frame.iy,frame.ix_before[8],frame.ix_before[2],frame.ix_before[3],frame.ix_before[4],frame.ix_before[5],frame.ix_before[9],frame.glyphs,frame.steps,frame.renderer_flags,diff,frame.sp);
   fflush(stdout);frame_active=0;frame_found=1;
  }
 }
 if(highlight_active&&cpu_get_pc(c->cpu)==hi_ret&&cpu_get_sp(c->cpu)==((hi_sp+2)&65535)){
  xAdr a=mem_get_xadr(c->mem,hi_ret);
  if(a.type==MEM_ROM&&a.abs/16384==5){
   for(int j=0;j<6912;j++)hi_diff+=hi_before[j]!=memRd(c->mem,0x4000+j);
   printf("HIGHLIGHT attr_before=%02x highlight_attr=%02x attr_after=%02x glyphs=%u steps=%u rom_mask=%04x screen_delta=%u\n",hi_attr,hi_target,memRd(c->mem,c->cpu->regIX+6),hi_glyphs,hi_steps,hi_banks,hi_diff);
   fflush(stdout);highlight_active=0;highlight_found=1;
  }
 }
 return n;
}
#define compExec(c) observe_exec(c)
'''+s[idx:]
needle='printf("post_keys PC='
lead,s=s.split('static int scorp_run',1)
assert needle in s
s=s.replace(needle,'printf("FRAME_CAPTURE found=%d highlight_found=%d\\n",frame_found,highlight_found);if(!frame_found)return 88;\n    '+needle,1)
(r/'capture.c').write_text(lead+'static int scorp_run'+s)
subprocess.run(['gcc','-std=gnu99','-O1','-DWORDS_LITTLE_ENDIAN','-DHAVEZLIB','-I'+str(src),'-I'+str(src.parent),'-I'+str(r),'-c',str(r/'capture.c'),'-o',str(r/'capture.o')],check=True)
subprocess.run(['gcc','-o',str(r/'capture'),str(r/'capture.o'),*[str(p) for p in (root/'headless/obj').glob('*.o') if p.name!='run.c.o'],'-lm','-ldl','-lz'],check=True)
