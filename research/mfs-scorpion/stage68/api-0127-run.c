/* Isolated public ROM2 JP 011E serial-output service; no drives. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
#include "spectrum.h"
#include "cpu/Z80/z80.h"
#include "croc_model.h"
#include "regions.h"
static unsigned char rom[524288];
static int mode,armed,nout,t0,in_ready;
static unsigned ports[16],values[16],times[16];
static int mread(Computer*c,int a,int m){
 int v=stdMRd(c,a,m);xAdr p=mem_get_xadr(c->mem,a);
 if(armed&&p.type==MEM_ROM){
  if(mode==1&&p.abs>=0x88a3&&p.abs<0x88f0){printf("Lab59 conflict: CPU read ROM2 #%04x before executing overwritten routine\n",p.abs&16383);exit(77);}
  if(mode==2&&patched_offset(p.abs)){fprintf(stderr,"Lab59 unexpected patched read %04x\n",p.abs);exit(97);}
 }
 return v;
}
static void out(Computer*c,int p,int v){
 if(armed){assert((p==0xfffd||p==0xbffd)&&nout<16);ports[nout]=p;values[nout]=v;times[nout]=c->tickCount-t0;nout++;}
 croc_out(c,p,v);
}
/* Deterministic simulated peripheral handshake: two busy reads then ready.
   Keyboard ports still use the real Xpeccy model. */
static int in(Computer*c,int p){
 if(armed&&p==0xfffd){in_ready++;return in_ready<=2?0x40:0;}
 return croc_in(c,p);
}
int main(int argc,char**argv){
 assert(argc==3);mode=atoi(argv[2]);FILE*f=fopen(argv[1],"rb");assert(f&&fread(rom,1,sizeof rom,f)==sizeof rom&&fgetc(f)==EOF);fclose(f);
 Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);
 memcpy(c->mem->romData,rom,sizeof rom);HardWare h=*c->hw;h.mapMem=croc_map;h.out=out;h.in=in;h.mrd=mread;h.mwr=stdMWr;c->hw=&h;
 c->reg[510]=c->reg[511]=0;vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);
 difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);compSetBaseFrq(c,3.5);compSetTurbo(c,1);compReset(c,RES_SHADOW);
 croc_page(c,0x7ffd,7);
 const unsigned char code[]={0xf3,0xcd,0x27,0x01,0x76};
 comp_kbd_release(c);memWr(c->mem,0x5b5f,6);memWr(c->mem,0x5b60,0);
 for(unsigned i=0;i<sizeof code;i++)memWr(c->mem,0x8000+i,code[i]);
 for(unsigned a=0;a<256;a++){
  cpu_set_reg(c->cpu,"A",a);cpu_set_reg(c->cpu,"BC",0);cpu_set_reg(c->cpu,"DE",0);cpu_set_reg(c->cpu,"HL",0);
  cpu_set_flag(c->cpu,0);cpu_set_reg(c->cpu,"SP",0xbff0);c->cpu->flgHALT=0;cpu_set_pc(c->cpu,0x8000);
  nout=0;in_ready=0;t0=c->tickCount;armed=1;unsigned n=0;
  while(n<10000&&cpu_get_pc(c->cpu)!=0x8004){compExec(c);n++;}
  armed=0;assert(n<10000&&cpu_get_sp(c->cpu)==0xbff0&&nout==12&&in_ready==3);
  assert(ports[0]==0xfffd&&values[0]==0x0e);
  for(unsigned j=1;j<12;j++)assert(ports[j]==0xbffd&&(values[j]==0xf6||values[j]==0xfe));
  printf("%02x T=%d F=%02x BC=%04x DE=%04x HL=%04x",a,c->tickCount-t0,cpu_get_flag(c->cpu),cpu_get_reg(c->cpu,"BC",NULL),cpu_get_reg(c->cpu,"DE",NULL),cpu_get_reg(c->cpu,"HL",NULL));
  for(unsigned j=0;j<12;j++)printf(" %04x:%02x@%u",ports[j],values[j],times[j]);puts("");
 }
 assert(!memcmp(c->mem->romData,rom,sizeof rom));
 return 0;
}
