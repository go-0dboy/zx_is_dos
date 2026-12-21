from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
root=r.parent/'stage4';src=root/'Xpeccy-0.6.20260820/src/libxpeccy'
s=(r.parent/'stage27/replay.c').read_text().split('static GlyphCapture',1)[0]
s=s.replace('#include "capture.h"','#include "capture.h"\n#include "placement.h"')
s=s.replace('range(a,START,LENGTH)||range(a,FONT,2048)','range(a,START,LENGTH)||range(a,MENU,MENU_LEN)||range(a,BRIDGE,BRIDGE_LEN)||range(a,CALLBACK_POINTER,9)||range(a,CALLBACK_TABLE,2)||range(a,STRING,64)||range(a,FONT,2048)')
s=s.replace('range(a,IY_STATE,16)','range(a,IY_STATE,64)')
s=s.replace('m1&&range(a,START,LENGTH)','m1&&(range(a,START,LENGTH)||range(a,MENU,MENU_LEN)||range(a,BRIDGE,BRIDGE_LEN))')
s=s.replace('range(a,IX_STATE,16)||range(a,IY_STATE,64)||range(a,0xff00,256))&&p.type','range(a,IX_STATE,16)||range(a,IY_STATE,64)||range(a,STRING,64)||range(a,0xff00,256))&&p.type')
s+=r'''
static LineCapture g[5];static unsigned char renderer[LENGTH],menu[MENU_LEN],bridge[BRIDGE_LEN],font[2048];
static unsigned row,glyphs,totalglyphs,highlight,checks,callbacks;
static void putword(Computer*c,int a,int v){memWr(c->mem,a,v&255);memWr(c->mem,a+1,v>>8);}
static unsigned regs_diff(Computer*c,LineCapture*p,int after){
 unsigned h=after?p->post_hl:p->hl;
 if(!after&&p->kind&&h==0x13d6)h=LOOP_ADDRESS;
 return (c->cpu->regA!=(after?p->post_a:p->a))+(cpu_get_flag(c->cpu)!=(after?p->post_f:p->f))+(c->cpu->regBC!=(after?p->post_bc:p->bc))+(c->cpu->regDE!=(after?p->post_de:p->de))+(c->cpu->regHL!=h);
}
static void check_before(Computer*c,LineCapture*p){
 unsigned sd=diff(c,0x4000,p->screen_before,6912),xd=diff(c,IX_STATE,p->ix_before,16),yd=diff(c,IY_STATE,p->iy_before,64),rd=regs_diff(c,p,0);
 printf("LINE_ENTRY case=%u screen_diff=%u ix_diff=%u iy_diff=%u reg_diff=%u\n",row,sd,xd,yd,rd);fflush(stdout);
 assert(!sd&&!xd&&!yd&&!rd);
}
static void check_after(Computer*c,LineCapture*p){
 unsigned sd=diff(c,0x4000,p->screen_after,6912),xd=diff(c,IX_STATE,p->ix_after,16),yd=diff(c,IY_STATE,p->iy_after,64),rd=regs_diff(c,p,1);
 printf("LINE_REPLAY case=%u kind=%u glyphs=%u screen_diff=%u ix_diff=%u iy_diff=%u reg_diff=%u attr=%02x\n",row,p->kind,glyphs,sd,xd,yd,rd,memRd(c->mem,IX_STATE+6));fflush(stdout);
 assert(!sd&&!xd&&!yd&&!rd&&glyphs==p->glyphs);checks++;glyphs=0;
}
static void check_bridge(Computer*c){
 assert(row<5&&glyphs<g[row].glyphs);
 unsigned i=memRd(c->mem,IY_STATE+9),j=memRd(c->mem,IY_STATE+0x0e),w=memRd(c->mem,IX_STATE+7);
 assert(!(i&0x51)&&!(j&2)&&!(w&0x30)&&c->cpu->regA>=0x20&&memRd(c->mem,IX_STATE+10)==6);
 assert(c->cpu->regA==g[row].chars[glyphs]&&memRd(c->mem,IX_STATE+6)==g[row].attrs[glyphs]);
 glyphs++;totalglyphs++;
}
int main(int argc,char**argv){
 assert(argc==7);get_file(argv[1],g,sizeof g);get_file(argv[2],renderer,sizeof renderer);get_file(argv[3],menu,sizeof menu);get_file(argv[4],bridge,sizeof bridge);get_file(argv[5],font,sizeof font);
 assert(sizeof(LineCapture)==16288);
 for(int i=0;i<5;i++){assert(g[i].kind==(i==4)&&g[i].glyphs==19&&!g[i].flags&&g[i].f67d==2&&g[i].list==0&&g[i].end==3&&!memcmp(font,g[i].font,2048));if(i)assert(!memcmp(g[i-1].screen_after,g[i].screen_before,6912));}
 Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);
 get_file(argv[6],c->mem->romData,524288);
 HardWare hw=*c->hw;hw.mapMem=croc_map;hw.out=port_out;hw.in=port_in;hw.mrd=watch_read;hw.mwr=watch_write;c->hw=&hw;
 c->reg[510]=0;c->reg[511]=0;
 vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);
 compReset(c,RES_SHADOW);croc_page(c,0x7ffd,6);
 assert(mem_get_xadr(c->mem,MENU).type==MEM_RAM&&mem_get_xadr(c->mem,MENU).abs/16384==6);
 copy_in(c,START,renderer,LENGTH);copy_in(c,MENU,menu,MENU_LEN);copy_in(c,BRIDGE,bridge,BRIDGE_LEN);
 copy_in(c,0x4000,g[0].screen_before,6912);copy_in(c,FONT,font,2048);copy_in(c,IX_STATE,g[0].ix_before,16);copy_in(c,IY_STATE,g[0].iy_before,64);
 putword(c,POINTER,FONT);putword(c,CALLBACK_POINTER,CALLBACK_TABLE);putword(c,CALLBACK_TABLE,CALLBACK);putword(c,ROW_BASE,g[0].list);putword(c,ROW_END,g[0].end);
 memWr(c->mem,SAVED_A,g[0].dda7);memWr(c->mem,TYPE,g[0].f67d);memWr(c->mem,MASK,MASK_VALUE);
 putword(c,STACK,STOP);
 c->cpu->regSP=STACK;c->cpu->regIX=IX_STATE;c->cpu->regIY=IY_STATE;c->cpu->regA=g[0].a;c->cpu->regBC=g[0].bc;c->cpu->regDE=g[0].de;c->cpu->regHL=g[0].hl;
 // #14FD saves the caller's flags before XOR A; the captured highlight entry
 // is after that restoration and the flag-neutral LD/PUSH/CALL prefix.
 cpu_set_flag(c->cpu,g[4].f);c->cpu->flgIFF1=0;c->cpu->flgIFF2=0;c->cpu->flgHALT=0;cpu_set_pc(c->cpu,MENU);
 active=1;unsigned steps=0;
 while(cpu_get_pc(c->cpu)!=CHECK&&steps<100000){
  unsigned pc=cpu_get_pc(c->cpu);
  if(pc==BRIDGE)check_bridge(c);
  if(pc==CALLBACK){assert(row<5&&(c->cpu->regHL==g[row].ix_before[0]));callbacks++;}
  if(pc==LINE_START&&!highlight){assert(row<4);check_before(c,&g[row]);}
  if(pc==LINE_RETURN){assert(row<4&&!highlight);check_after(c,&g[row]);row++;}
  if(pc==HIGHLIGHT){assert(row==4&&!highlight);check_before(c,&g[4]);highlight=1;}
  if(c->cpu->flgHALT){fprintf(stderr,"Unexpected HALT PC=%04x\n",pc);return 97;}
  compExec(c);steps++;
 }
 active=0;
 assert(row==4&&highlight&&cpu_get_pc(c->cpu)==CHECK);
 check_after(c,&g[4]);
 assert(checks==5&&totalglyphs==95&&callbacks==5&&cpu_get_sp(c->cpu)==STACK-2&&memRd(c->mem,STACK-2)==(LOOP_ADDRESS&255)&&memRd(c->mem,STACK-1)==(LOOP_ADDRESS>>8)&&c->p7FFD==6);
 printf("MENU_PASS rows=4 highlight=1 checks=%u glyphs=%u callbacks=%u steps=%u reads=%u writes=%u screen_writes=%u PC=%04x SP=%04x P7=%02x\n",checks,totalglyphs,callbacks,steps,reads,writes,screen_writes,cpu_get_pc(c->cpu),cpu_get_sp(c->cpu),c->p7FFD);
 return 0;
}
'''
(r/'replay.c').write_text(s)
subprocess.run(['gcc','-std=gnu99','-O1','-DWORDS_LITTLE_ENDIAN','-DHAVEZLIB','-I'+str(src),'-I'+str(src.parent),'-I'+str(r.parent/'stage22'),'-c',str(r/'replay.c'),'-o',str(r/'replay.o')],check=True)
subprocess.run(['gcc','-o',str(r/'replay'),str(r/'replay.o'),*[str(p) for p in (root/'headless/obj').glob('*.o') if p.name!='run.c.o'],'-lm','-ldl','-lz'],check=True)
