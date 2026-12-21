from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
root=r.parent/'stage4';src=root/'Xpeccy-0.6.20260820/src/libxpeccy'
s=(r.parent/'stage27/replay.c').read_text().split('static GlyphCapture',1)[0]
s=s.replace('#include "capture.h"','#include "capture.h"\n#include "placement.h"')
s=s.replace('range(a,START,LENGTH)||range(a,FONT,2048)','range(a,START,LENGTH)||range(a,FRAME_START,FRAME_LEN)||range(a,BRIDGE,BRIDGE_LEN)||range(a,SAVE,14)||range(a,FONT,2048)')
s=s.replace('range(a,IY_STATE,16)','range(a,IY_STATE,64)')
s=s.replace('m1&&range(a,START,LENGTH)','m1&&(range(a,START,LENGTH)||range(a,FRAME_START,FRAME_CODE_LEN)||range(a,BRIDGE,BRIDGE_LEN))')
s=s.replace('range(a,IX_STATE,16)||range(a,IY_STATE,64)||range(a,0xff00,256))&&p.type','range(a,IX_STATE,16)||range(a,IY_STATE,64)||range(a,SAVE,14)||range(a,0xff00,256))&&p.type')
s+=r'''
static FrameCapture g;static unsigned char code[LENGTH],frame[FRAME_LEN],bridge[BRIDGE_LEN],font[2048];
static unsigned calls,checkpoint;
static void check_bridge(Computer*c){
 unsigned i=memRd(c->mem,IY_STATE+9),j=memRd(c->mem,IY_STATE+0x0e),w=memRd(c->mem,IX_STATE+7);
 assert(!(i&0x51)&&!(j&2)&&!(w&0x30)&&c->cpu->regA>=0x20&&memRd(c->mem,IX_STATE+10)==8);
 calls++;
}
int main(int argc,char**argv){
 assert(argc==7);get_file(argv[1],&g,sizeof g);get_file(argv[2],code,sizeof code);get_file(argv[3],frame,sizeof frame);get_file(argv[4],bridge,sizeof bridge);get_file(argv[5],font,sizeof font);
 assert(sizeof(FrameCapture)==16128);
 assert(g.hl==0&&!g.renderer_flags&&g.glyphs==40&&(g.ix_before[8]&0x38)<=0x10&&!memcmp(font,g.font,2048));
 Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);
 get_file(argv[6],c->mem->romData,524288);
 HardWare hw=*c->hw;hw.mapMem=croc_map;hw.out=port_out;hw.in=port_in;hw.mrd=watch_read;hw.mwr=watch_write;c->hw=&hw;
 c->reg[510]=0;c->reg[511]=0;
 vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);
 compReset(c,RES_SHADOW);croc_page(c,0x7ffd,6);
 assert(mem_get_xadr(c->mem,FRAME_START).type==MEM_RAM&&mem_get_xadr(c->mem,FRAME_START).abs/16384==6);
 copy_in(c,START,code,LENGTH);copy_in(c,FRAME_START,frame,FRAME_LEN);copy_in(c,BRIDGE,bridge,BRIDGE_LEN);
 copy_in(c,0x4000,g.screen_before,6912);copy_in(c,FONT,font,2048);copy_in(c,IX_STATE,g.ix_before,16);copy_in(c,IY_STATE,g.iy_before,64);copy_in(c,SAVE,g.saved_before,14);
 memWr(c->mem,POINTER,FONT&255);memWr(c->mem,POINTER+1,FONT>>8);
 memWr(c->mem,STACK,STOP&255);memWr(c->mem,STACK+1,STOP>>8);
 c->cpu->regSP=STACK;c->cpu->regIX=IX_STATE;c->cpu->regIY=IY_STATE;c->cpu->regA=g.a;c->cpu->regBC=g.bc;c->cpu->regDE=g.de;c->cpu->regHL=g.hl;
 cpu_set_flag(c->cpu,g.f);c->cpu->flgIFF1=0;c->cpu->flgIFF2=0;c->cpu->flgHALT=0;cpu_set_pc(c->cpu,FRAME_START);
 active=1;unsigned steps=0;
 while(cpu_get_pc(c->cpu)!=STOP&&steps<50000){
  unsigned pc=cpu_get_pc(c->cpu);
  if(pc==BRIDGE)check_bridge(c);
  if(pc==FRAME_CHECK){
   unsigned sd=diff(c,0x4000,g.screen_after,6912),xd=diff(c,IX_STATE,g.ix_after,16),yd=diff(c,IY_STATE,g.iy_after,64),bd=diff(c,SAVE,g.saved_after,14);
   unsigned regs=(c->cpu->regA!=g.post_a)+(cpu_get_flag(c->cpu)!=g.post_f)+(c->cpu->regBC!=g.post_bc)+(c->cpu->regDE!=g.post_de)+(c->cpu->regHL!=g.post_hl);
   printf("FRAME_REPLAY glyphs=%u native_glyphs=%u steps=%u native_steps=%u screen_diff=%u ix_diff=%u iy_diff=%u saved_diff=%u reg_diff=%u SP=%04x\n",calls,g.glyphs,steps,g.steps,sd,xd,yd,bd,regs,cpu_get_sp(c->cpu));fflush(stdout);
   assert(!sd&&!xd&&!yd&&!bd&&!regs&&calls==g.glyphs&&cpu_get_sp(c->cpu)==STACK);
   checkpoint++;
  }
  compExec(c);steps++;
 }
 active=0;
 unsigned sd=diff(c,0x4000,g.screen_after,6912),xd=diff(c,IX_STATE,g.ix_before,16),yd=diff(c,IY_STATE,g.iy_after,64),bd=diff(c,SAVE,g.saved_after,14);
 printf("FRAME_RETURN checkpoint=%u PC=%04x SP=%04x P7=%02x screen_diff=%u restored_ix_diff=%u iy_diff=%u saved_diff=%u reads=%u writes=%u screen_writes=%u\n",checkpoint,cpu_get_pc(c->cpu),cpu_get_sp(c->cpu),c->p7FFD,sd,xd,yd,bd,reads,writes,screen_writes);fflush(stdout);
 assert(steps<50000&&checkpoint==1&&!sd&&!xd&&!yd&&!bd&&c->p7FFD==6&&cpu_get_sp(c->cpu)==STACK+2&&screen_writes>0);
 puts("FRAME PASS");
 return 0;
}
'''
(r/'replay.c').write_text(s)
subprocess.run(['gcc','-std=gnu99','-O1','-DWORDS_LITTLE_ENDIAN','-DHAVEZLIB','-I'+str(src),'-I'+str(src.parent),'-I'+str(r.parent/'stage22'),'-c',str(r/'replay.c'),'-o',str(r/'replay.o')],check=True)
subprocess.run(['gcc','-o',str(r/'replay'),str(r/'replay.o'),*[str(p) for p in (root/'headless/obj').glob('*.o') if p.name!='run.c.o'],'-lm','-ldl','-lz'],check=True)
