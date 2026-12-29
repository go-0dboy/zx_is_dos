/* ROM2 public #012A: actual Z80 printer screen dump into a simulated ready
   peripheral. Capture raw I/O events including T-states; no physical device. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <assert.h>
#include "spectrum.h"
#include "cpu/Z80/z80.h"
#include "croc_model.h"
#include "regions.h"
static unsigned char rom[524288],scr[6912];
static int mode,armed;
static uint32_t t0,serial_count,serial_select,other_count,read_count;
static FILE*trace;
static void event(uint32_t type,uint32_t p,uint32_t v,uint32_t t){
 uint32_t entry[]={type,p,v,t};assert(fwrite(entry,sizeof entry,1,trace)==1);
}
static int readmem(Computer*c,int a,int m){
 int v=stdMRd(c,a,m);xAdr p=mem_get_xadr(c->mem,a);
 if(armed&&p.type==MEM_ROM){
  if(mode==1&&p.abs>=0x88f0&&p.abs<0x8985){printf("Lab61 conflict: ROM2 read #%04x\n",p.abs&16383);exit(77);}
  if(mode==2&&patched_offset(p.abs)){fprintf(stderr,"Unexpected patched ROM read #%04x PC=%04x\n",p.abs,cpu_get_pc(c->cpu));exit(97);}
 }
 return v;
}
static void out(Computer*c,int p,int v){
 if(armed){
  assert(p==0xfffd||p==0xbffd||p==0x7ffd||((p&255)==0xfe));
  unsigned pc=cpu_get_pc(c->cpu);
  if(p==0xfffd&&pc>=0x08a3&&pc<0x08f0){assert(v==0x0e);serial_select++;}
  else if(p==0xbffd&&pc>=0x08a3&&pc<0x08f0){assert(v==0xf6||v==0xfe);serial_count++;}
  else other_count++;
  event(1,p,v,c->tickCount-t0);
 }
 croc_out(c,p,v);
}
static int in(Computer*c,int p){
 if(armed&&p==0xfffd&&cpu_get_pc(c->cpu)>=0x08a3&&cpu_get_pc(c->cpu)<0x08f0){read_count++;event(0,p,0,c->tickCount-t0);return 0;}
 return croc_in(c,p);
}
int main(int argc,char**argv){
 assert(argc==4);mode=atoi(argv[2]);trace=fopen(argv[3],"wb");assert(trace);
 FILE*f=fopen(argv[1],"rb");assert(f&&fread(rom,1,sizeof rom,f)==sizeof rom&&fgetc(f)==EOF);fclose(f);
 Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);
 memcpy(c->mem->romData,rom,sizeof rom);HardWare h=*c->hw;h.mapMem=croc_map;h.out=out;h.in=in;h.mrd=readmem;h.mwr=stdMWr;c->hw=&h;
 c->reg[510]=c->reg[511]=0;vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);
 difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);compSetBaseFrq(c,3.5);compSetTurbo(c,1);compReset(c,RES_SHADOW);
 comp_kbd_release(c);
 for(unsigned i=0;i<2000000;i++)compExec(c);
 assert(c->p7FFD==7&&cpu_get_pc(c->cpu)>=0x3680&&cpu_get_pc(c->cpu)<0x3688);
 for(unsigned i=0;i<sizeof scr;i++){scr[i]=(i*73+(i>>5)*17+31)&255;memWr(c->mem,0x4000+i,scr[i]);}
 const unsigned char code[]={0xf3,0xcd,0x2a,0x01,0x76};
 memWr(c->mem,0x5b5f,6);memWr(c->mem,0x5b60,0);
 for(unsigned j=0;j<sizeof code;j++)memWr(c->mem,0x8000+j,code[j]);
 cpu_set_reg(c->cpu,"SP",0xbff0);cpu_set_pc(c->cpu,0x8000);
 t0=c->tickCount;armed=1;unsigned n=0;
 while(n<30000000&&cpu_get_pc(c->cpu)!=0x8004){compExec(c);n++;}
 armed=0;assert(n<30000000&&cpu_get_sp(c->cpu)==0xbff0&&c->p7FFD==7);
 fprintf(stderr,"Observed count select=%u bits=%u read=%u other=%u steps=%u PC=%04x\n",serial_select,serial_count,read_count,other_count,n,cpu_get_pc(c->cpu));
 assert(serial_select==34102&&read_count==34102&&serial_count==34102*11);
 assert(!memcmp(c->mem->romData,rom,sizeof rom));
 for(unsigned i=0;i<sizeof scr;i++)assert(memRd(c->mem,0x4000+i)==scr[i]);
 assert(fclose(trace)==0);
 printf("PASS full dump bytes=%u serial_bits=%u read=%u other_ports=%u steps=%u T=%u A=%02x F=%02x BC=%04x DE=%04x HL=%04x\n",serial_select,serial_count,read_count,other_count,n,c->tickCount-t0,cpu_get_reg(c->cpu,"A",NULL),cpu_get_flag(c->cpu),cpu_get_reg(c->cpu,"BC",NULL),cpu_get_reg(c->cpu,"DE",NULL),cpu_get_reg(c->cpu,"HL",NULL));return 0;
}
