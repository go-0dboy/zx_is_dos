/* Execute recovered ROM2 helper routines with controlled RAM inputs. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
#include "spectrum.h"
#include "cpu/Z80/z80.h"
#include "croc_model.h"
#include "regions.h"
static unsigned char rom[524288];
static int mode,armed,target;
static int conflict(unsigned a){return (target==0x2a07&&a>=0x2a07&&a<0x2a11)||(target==0x3222&&a>=0x321e&&a<0x322b)||(target==0x2a11&&a>=0x2a11&&a<0x2a1a)||(target==0x30d6&&a>=0x30d0&&a<0x30df)||((target==0x30b4||target==0x30c6||target==0x32b7)&&a>=0x30b4&&a<0x30d0);}
static int rd(Computer*c,int a,int m){
 int v=stdMRd(c,a,m);xAdr p=mem_get_xadr(c->mem,a);
 if(armed&&p.type==MEM_ROM){
  unsigned addr=p.abs&16383;
  if(mode==1&&p.abs/16384==2&&conflict(addr)){
   printf("Previous ROM conflict: read ROM2 #%04x before executing overwritten helper\n",addr);exit(77);
  }
  if(mode==2&&patched_offset(p.abs)){fprintf(stderr,"Unexpected patched ROM read #%04x\n",p.abs);exit(97);}
 }
 return v;
}
static void out(Computer*c,int p,int v){assert(!armed);croc_out(c,p,v);}
static void wr(Computer*c,int a,int v){
 if(armed)assert((a>=0xbfe8&&a<0xbff0)||(target==0x3222&&a>=0xf9db&&a<=0xf9dd)||(target==0x2a11&&a>=0xf6ee&&a<=0xf6f0)||(target==0x30d6&&a>=0xf6f5&&a<=0xf6f9));
 stdMWr(c,a,v);
}
int main(int argc,char**argv){
 assert(argc==4);mode=atoi(argv[2]);target=strtol(argv[3],NULL,16);
 assert(target==0x2a07||target==0x3222||target==0x2a11||target==0x30d6||target==0x30b4||target==0x30c6||target==0x32b7);
 FILE*f=fopen(argv[1],"rb");assert(f&&fread(rom,1,sizeof rom,f)==sizeof rom&&fgetc(f)==EOF);fclose(f);
 Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);
 memcpy(c->mem->romData,rom,sizeof rom);HardWare h=*c->hw;h.mapMem=croc_map;h.out=out;h.in=croc_in;h.mrd=rd;h.mwr=wr;c->hw=&h;
 c->reg[510]=c->reg[511]=0;vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);
 difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);compSetBaseFrq(c,3.5);compSetTurbo(c,1);compReset(c,RES_SHADOW);
 croc_page(c,0x7ffd,7);
 unsigned char code[]={0xf3,0xcd,target&255,target>>8,0x76};
 for(unsigned i=0;i<sizeof code;i++)memWr(c->mem,0x8000+i,code[i]);
 for(unsigned i=0;i<256;i++){
  unsigned x=i,y=(i*17+3)&255,z=(i*73+11)&255;
  memWr(c->mem,0xf6ee,x);memWr(c->mem,0xf6ef,y);memWr(c->mem,0xf6f0,z);
  for(unsigned j=0;j<5;j++)memWr(c->mem,0xf9da+j,0xa5);
  for(unsigned j=0;j<7;j++)memWr(c->mem,0xf6f4+j,0xa5);
  cpu_set_reg(c->cpu,"A",i);cpu_set_reg(c->cpu,"BC",y*256+x);cpu_set_reg(c->cpu,"DE",0x5678);cpu_set_reg(c->cpu,"HL",0x9abc);
  cpu_set_flag(c->cpu,i);cpu_set_reg(c->cpu,"SP",0xbff0);c->cpu->flgHALT=0;cpu_set_pc(c->cpu,0x8000);
  unsigned t=c->tickCount,n=0;armed=1;
  while(n++<5000&&cpu_get_pc(c->cpu)!=0x8004)compExec(c);
  armed=0;assert(n<5000&&cpu_get_sp(c->cpu)==0xbff0);
  unsigned a=cpu_get_reg(c->cpu,"A",NULL),bc=cpu_get_reg(c->cpu,"BC",NULL),de=cpu_get_reg(c->cpu,"DE",NULL),hl=cpu_get_reg(c->cpu,"HL",NULL);
  if(target==0x2a07){assert(a==z&&bc==(y*256+x)&&de==0x5678&&hl==0xf6f1);for(unsigned j=0;j<5;j++)assert(memRd(c->mem,0xf9da+j)==0xa5);}
  else if(target==0x3222){assert(memRd(c->mem,0xf9da)==0xa5&&memRd(c->mem,0xf9de)==0xa5);for(unsigned j=0;j<3;j++)assert(memRd(c->mem,0xf9db+j)==rom[0x8000+0x321f+j]);}
  else if(target==0x2a11){assert(memRd(c->mem,0xf6ee)==x&&memRd(c->mem,0xf6ef)==y&&memRd(c->mem,0xf6f0)==i&&hl==0xf6f0&&de==0x5678);}
  else if(target==0x30d6){assert(memRd(c->mem,0xf6f4)==0xa5&&memRd(c->mem,0xf6fa)==0xa5);for(unsigned j=0;j<5;j++)assert(memRd(c->mem,0xf6f5+j)==rom[0x8000+0x30d1+j]);}
  else if(target==0x30b4||target==0x32b7){assert(a==i&&bc==y*256+x&&de==((target==0x32b7?0xf9de:0xec16)+35*x)%65536&&hl==0x23);}
  else {assert(a==i&&bc==y*256+x&&de==0x5678&&hl==(0xec16+35*x+y)%65536);}
  printf("%02x T=%u A=%02x F=%02x BC=%04x DE=%04x HL=%04x MEM=%02x%02x%02x\n",i,c->tickCount-t,a,cpu_get_flag(c->cpu),bc,de,hl,memRd(c->mem,0xf9db),memRd(c->mem,0xf9dc),memRd(c->mem,0xf9dd));
  if(target==0x30d6||target==0x2a11){for(unsigned j=0;j<13;j++)printf("%02x",memRd(c->mem,0xf6ee + j));puts("");}
 }
 assert(!memcmp(c->mem->romData,rom,sizeof rom));return 0;
}
