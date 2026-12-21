#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
#include "spectrum.h"
#include "cpu/Z80/z80.h"
#include "croc_model.h"
#include "capture.h"
#define START 0xc700
#define LENGTH 258
#define FONT 0xe000
#define IX_STATE 0xe800
#define IY_STATE 0xe820
#define POINTER 0xea03
#define STACK 0xffe0
#define STOP 0xc680
static int active;static unsigned reads,writes,screen_writes;
static int range(int a,int s,int n){return a>=s&&a<s+n;}
static int work_read(int a){return range(a,START,LENGTH)||range(a,FONT,2048)||range(a,IX_STATE,16)||range(a,IY_STATE,16)||range(a,POINTER,2)||range(a,0xff00,256);}
static int watch_read(Computer*c,int a,int m1){
 if(active){
  xAdr p=mem_get_xadr(c->mem,a);
  int ok=(m1&&range(a,START,LENGTH)&&p.type==MEM_RAM&&p.abs/16384==6)||
    (!m1&&((range(a,0x4000,6912)&&p.type==MEM_RAM&&p.abs/16384==5)||(work_read(a)&&p.type==MEM_RAM&&p.abs/16384==6)));
  if(!ok){fprintf(stderr,"UNEXPECTED READ %04x m1=%d PC=%04x bank=%d\n",a,m1,cpu_get_pc(c->cpu),p.abs/16384);exit(91);}
  reads++;
 }
 return stdMRd(c,a,m1);
}
static void watch_write(Computer*c,int a,int v){
 if(active){
  xAdr p=mem_get_xadr(c->mem,a);
  int scr=range(a,0x4000,6912)&&p.type==MEM_RAM&&p.abs/16384==5;
  int ok=scr||((range(a,IX_STATE,16)||range(a,IY_STATE,16)||range(a,0xff00,256))&&p.type==MEM_RAM&&p.abs/16384==6);
  if(!ok){fprintf(stderr,"UNEXPECTED WRITE %04x PC=%04x bank=%d\n",a,cpu_get_pc(c->cpu),p.abs/16384);exit(92);}
  writes++;screen_writes+=scr;
 }
 stdMWr(c,a,v);
}
static void port_out(Computer*c,int p,int v){if(active){fprintf(stderr,"UNEXPECTED OUT %04x\n",p);exit(93);}croc_out(c,p,v);}
static int port_in(Computer*c,int p){if(active){fprintf(stderr,"UNEXPECTED IN %04x\n",p);exit(94);}return croc_in(c,p);}
static void copy_in(Computer*c,int a,const unsigned char*b,int n){for(int k=0;k<n;k++)memWr(c->mem,a+k,b[k]);}
static unsigned diff(Computer*c,int a,const unsigned char*b,int n){unsigned d=0;for(int k=0;k<n;k++)d+=memRd(c->mem,a+k)!=b[k];return d;}
static void get_file(const char*p,void*b,int n){FILE*f=fopen(p,"rb");assert(f&&fread(b,1,n,f)==n&&fgetc(f)==EOF);fclose(f);}
static GlyphCapture g[4];static unsigned char code[LENGTH];
int main(int argc,char**argv){
 assert(argc==4);get_file(argv[1],g,sizeof g);get_file(argv[2],code,sizeof code);
 assert(sizeof(GlyphCapture)==16000);
 Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);
 get_file(argv[3],c->mem->romData,524288);
 HardWare hw=*c->hw;hw.mapMem=croc_map;hw.out=port_out;hw.in=port_in;hw.mrd=watch_read;hw.mwr=watch_write;c->hw=&hw;
 c->reg[510]=0;c->reg[511]=0;
 vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);
 compReset(c,RES_SHADOW);
 croc_page(c,0x7ffd,6);
 assert(mem_get_xadr(c->mem,START).type==MEM_RAM&&mem_get_xadr(c->mem,START).abs/16384==6);
 copy_in(c,START,code,LENGTH);
 copy_in(c,0x4000,g[0].screen_before,6912);
 copy_in(c,FONT,g[0].font_bytes,2048);
 memWr(c->mem,POINTER,FONT&255);memWr(c->mem,POINTER+1,FONT>>8);
 for(int i=0;i<4;i++){
  GlyphCapture*p=&g[i];assert(p->a==(unsigned char)"Copy"[i]&&p->ix_before[10]==6);
  assert(!diff(c,0x4000,p->screen_before,6912));
  // Only original interface state/font copied; no bitmap drawing by the host after initial preparation.
  assert(!memcmp(p->font_bytes,g[0].font_bytes,2048));
  copy_in(c,IX_STATE,p->ix_before,16);copy_in(c,IY_STATE,p->iy_before,16);
  memWr(c->mem,STACK,STOP&255);memWr(c->mem,STACK+1,STOP>>8);
  c->cpu->regSP=STACK;c->cpu->regIX=IX_STATE;c->cpu->regIY=IY_STATE;c->cpu->regA=p->a;c->cpu->regBC=p->bc;c->cpu->regDE=p->de;c->cpu->regHL=p->hl;
  cpu_set_flag(c->cpu,p->f);c->cpu->flgIFF1=0;c->cpu->flgIFF2=0;c->cpu->flgHALT=0;cpu_set_pc(c->cpu,START);
  reads=writes=screen_writes=0;active=1;unsigned steps=0;
  while(cpu_get_pc(c->cpu)!=STOP&&steps<10000){compExec(c);steps++;}
  active=0;
  unsigned sd=diff(c,0x4000,p->screen_after,6912),xd=diff(c,IX_STATE,p->ix_after,16),yd=diff(c,IY_STATE,p->iy_after,16);
  unsigned dd=(p->post_de>=p->font&&p->post_de<p->font+2048)?FONT+p->post_de-p->font:p->post_de;
  unsigned regs=(c->cpu->regA!=p->post_a)+(cpu_get_flag(c->cpu)!=p->post_f)+(c->cpu->regBC!=p->post_bc)+(c->cpu->regDE!=dd)+(c->cpu->regHL!=p->post_hl);
  printf("REPLAY %c steps=%u native_steps=%u screen_diff=%u ix_diff=%u iy_diff=%u reg_diff=%u reads=%u writes=%u screen_writes=%u PC=%04x SP=%04x P7=%02x\n",p->a,steps,p->steps,sd,xd,yd,regs,reads,writes,screen_writes,cpu_get_pc(c->cpu),cpu_get_sp(c->cpu),c->p7FFD);fflush(stdout);
  assert(steps<10000&&!sd&&!xd&&!yd&&!regs&&screen_writes>0&&cpu_get_sp(c->cpu)==STACK+2&&c->p7FFD==6);
 }
 puts("COPY GLYPH REPLAY PASS");
 return 0;
}
