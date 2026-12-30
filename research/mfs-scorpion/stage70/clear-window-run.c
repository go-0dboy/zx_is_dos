/* Execute recovered ROM2 #1630 with a controlled window descriptor.
   Real ROM2->ROM3 calls. Compare touched screen and register state. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <assert.h>
#include "spectrum.h"
#include "cpu/Z80/z80.h"
#include "croc_model.h"
#include "regions.h"
static unsigned char rom[524288],scr[6912],before[1048576];
static int mode,armed;
static int rd(Computer*c,int a,int m){
 int v=stdMRd(c,a,m);xAdr p=mem_get_xadr(c->mem,a);
 if(armed&&p.type==MEM_ROM){
  if(mode==1&&p.abs>=0x9630&&p.abs<0x9639){printf("Lab62 conflict ROM2 #%04x\n",p.abs&16383);exit(77);}
  if(mode==2&&patched_offset(p.abs)){fprintf(stderr,"Unexpected patched ROM read #%04x PC=%04x\n",p.abs,cpu_get_pc(c->cpu));exit(97);}
 }
 return v;
}
static void out(Computer*c,int p,int v){
 if(armed)assert(p==0x7ffd||p==0xfffd||p==0xbffd||(p&255)==0xfe);
 croc_out(c,p,v);
}
int main(int argc,char**argv){
 assert(argc==4);mode=atoi(argv[2]);FILE*dump=fopen(argv[3],"wb");assert(dump);
 FILE*f=fopen(argv[1],"rb");assert(f&&fread(rom,1,sizeof rom,f)==sizeof rom&&fgetc(f)==EOF);fclose(f);
 Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);
 memcpy(c->mem->romData,rom,sizeof rom);HardWare h=*c->hw;h.mapMem=croc_map;h.out=out;h.in=croc_in;h.mrd=rd;h.mwr=stdMWr;c->hw=&h;
 c->reg[510]=c->reg[511]=0;vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);
 difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);compSetBaseFrq(c,3.5);compSetTurbo(c,1);compReset(c,RES_SHADOW);
 comp_kbd_release(c);for(unsigned i=0;i<2000000;i++)compExec(c);
 assert(c->p7FFD==7&&cpu_get_pc(c->cpu)>=0x3680&&cpu_get_pc(c->cpu)<0x3688);
 const unsigned char code[]={0xf3,0xcd,0x30,0x16,0x76};
 for(unsigned i=0;i<sizeof code;i++)memWr(c->mem,0x8000+i,code[i]);
 for(unsigned test=0;test<16;test++){
  unsigned offset=1+test%4,last=test/4;
  for(unsigned i=0;i<sizeof scr;i++){scr[i]=((i*73+test*17)%255)+1;memWr(c->mem,0x4000+i,scr[i]);}
  memWr(c->mem,0x9001,offset);memWr(c->mem,0xec15,last);
  memWr(c->mem,0xec0f,0x47);memWr(c->mem,0xec10,0x00);
  memWr(c->mem,0xec11,0x47);memWr(c->mem,0xec12,0x00);memWr(c->mem,0xec13,0);
  cpu_set_reg(c->cpu,"IX",0x9000);
  cpu_set_reg(c->cpu,"A",0);cpu_set_reg(c->cpu,"BC",0);cpu_set_reg(c->cpu,"DE",0);cpu_set_reg(c->cpu,"HL",0);
  cpu_set_flag(c->cpu,0);cpu_set_reg(c->cpu,"SP",0xbff0);cpu_set_pc(c->cpu,0x8000);
  memcpy(before,c->mem->ramData,sizeof before);
  armed=1;unsigned n=0,t=c->tickCount;
  while(n++<100000&&cpu_get_pc(c->cpu)!=0x8004)compExec(c);
  armed=0;assert(n<100000&&cpu_get_sp(c->cpu)==0xbff0&&c->p7FFD==7);
  unsigned zero=0,changed=0;
  for(unsigned i=0;i<sizeof scr;i++){
   unsigned v=memRd(c->mem,0x4000+i);zero+=i<6144&&v==0;changed+=v!=scr[i];scr[i]=v;
  }
  assert(zero==(last+1)*256);
  assert(!memcmp(before+8*16384,c->mem->ramData+8*16384,sizeof before-8*16384));
  assert(fwrite(scr,1,sizeof scr,dump)==sizeof scr);
  printf("test=%u offset=%u last=%u clear_pixels=%u changed=%u steps=%u T=%u A=%02x F=%02x BC=%04x DE=%04x HL=%04x\n",test,offset,last,zero,changed,n,c->tickCount-t,cpu_get_reg(c->cpu,"A",NULL),cpu_get_flag(c->cpu),cpu_get_reg(c->cpu,"BC",NULL),cpu_get_reg(c->cpu,"DE",NULL),cpu_get_reg(c->cpu,"HL",NULL));
 }
 assert(!memcmp(c->mem->romData,rom,sizeof rom));assert(fclose(dump)==0);
 return 0;
}
