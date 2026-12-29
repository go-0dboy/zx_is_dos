/* Differential tests for restored ROM2 editor leaves, including reverse scan and direct read. */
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
static int rd(Computer*c,int a,int m){
 int v=stdMRd(c,a,m);xAdr p=mem_get_xadr(c->mem,a);
 if(armed&&p.type==MEM_ROM){
  unsigned addr=p.abs&16383;
  assert(p.abs/16384==2);
  if(mode==1&&(addr>=0x322b&&addr<0x3251)){printf("Lab68 conflict at #%04x\n",addr);exit(77);}
  if(mode==2&&patched_offset(p.abs)){fprintf(stderr,"Unexpected patched ROM read #%04x\n",p.abs);exit(97);}
 }
 return v;
}
static void out(Computer*c,int p,int v){assert(!armed);croc_out(c,p,v);}
static void wr(Computer*c,int a,int v){if(armed)assert((a>=0xbfd0&&a<0xbff0)||(target==0x322b&&a>=0xf9db&&a<0xf9de)||(target==0x29f8&&((a>=0xf6ee&&a<=0xf6f0)||(a>=0x9006&&a<=0x9007)||(a>=0x5800&&a<0x5b00))));stdMWr(c,a,v);}
int main(int argc,char**argv){
 assert(argc==4);mode=atoi(argv[2]);target=strtol(argv[3],NULL,16);assert(target==0x2a1a||target==0x2e41||target==0x29f8||target==0x2e63||target==0x2e7b||target==0x322b);
 FILE*f=fopen(argv[1],"rb");assert(f&&fread(rom,1,sizeof rom,f)==sizeof rom&&fgetc(f)==EOF);fclose(f);
 Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);
 memcpy(c->mem->romData,rom,sizeof rom);HardWare h=*c->hw;h.mapMem=croc_map;h.out=out;h.in=croc_in;h.mrd=rd;h.mwr=wr;c->hw=&h;
 c->reg[510]=c->reg[511]=0;vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);
 difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);compSetBaseFrq(c,3.5);compSetTurbo(c,1);compReset(c,RES_SHADOW);croc_page(c,0x7ffd,7);
 unsigned char code[]={0xf3,0xcd,target&255,target>>8,0x76};
 for(unsigned i=0;i<sizeof code;i++)memWr(c->mem,0x8000+i,code[i]);
 for(unsigned j=0;j<32;j++)for(unsigned i=0;i<35;i++)memWr(c->mem,0xec16+35*j+i,(37*j+73*i+11)&255);
 unsigned cases=target==0x322b?32*4:target==0x2a1a?32*32:target==0x29f8?32*24:32*6;
 for(unsigned k=0;k<cases;k++){
  unsigned x=target==0x2a1a?k/32:target==0x29f8?k/24:k/6,y=target==0x2a1a?k%32:target==0x29f8?k%24:k%6,b=x,cc=y;
  unsigned attr=0x5800+32*cc+b,oldattr=(k*13+0x5a)&255;
  unsigned count=k/4+1,ptr=(unsigned[]){0xf100,0xf9a0,0xfffe,0xf020}[k%4];
  if(target==0x322b){memWr(c->mem,0xf9db,count);memWr(c->mem,0xf9dc,ptr&255);memWr(c->mem,0xf9dd,ptr>>8);}
  if(target==0x29f8){memWr(c->mem,0x9001,0);memWr(c->mem,0x9006,0xa5);memWr(c->mem,0x9007,0xa5);memWr(c->mem,attr,oldattr);cpu_set_reg(c->cpu,"IX",0x9000);}
  if(target==0x2e41||target==0x2e63||target==0x2e7b){
   /* Test zero, current nonzero, preceding nonzero, following nonzero,
      alternating nonzero, and a single nonzero at the right boundary. */
   for(unsigned i=0;i<35;i++)memWr(c->mem,0x9000+i,y==4?(i&1):0);
   if(y==1)memWr(c->mem,0x9000+b,0x41);
   if(y==2&&b)memWr(c->mem,0x9000+b-1,0x42);
   if(y==3&&b<31)memWr(c->mem,0x9000+b+1,0x43);
   if(y==5)memWr(c->mem,0x901e,0x44);
  }
  cpu_set_reg(c->cpu,"A",(k*17+3)&255);cpu_set_reg(c->cpu,"BC",b*256+cc);cpu_set_reg(c->cpu,"DE",0x9000);cpu_set_reg(c->cpu,"HL",0x9abc);
  cpu_set_flag(c->cpu,(k*73+11)&255);cpu_set_reg(c->cpu,"SP",0xbff0);c->cpu->flgHALT=0;cpu_set_pc(c->cpu,0x8000);
  unsigned t=c->tickCount,n=0;armed=1;
  while(n++<5000&&cpu_get_pc(c->cpu)!=0x8004)compExec(c);
  armed=0;assert(n<5000&&cpu_get_sp(c->cpu)==0xbff0);
  unsigned a=cpu_get_reg(c->cpu,"A",NULL),bc=cpu_get_reg(c->cpu,"BC",NULL),de=cpu_get_reg(c->cpu,"DE",NULL),hl=cpu_get_reg(c->cpu,"HL",NULL);
  if(target==0x322b){
   assert(a==count-1&&bc==b*256+cc&&de==0x9000&&hl==ptr-35&&(cpu_get_flag(c->cpu)&1));
   assert(memRd(c->mem,0xf9db)==count-1&&(memRd(c->mem,0xf9dc)|(memRd(c->mem,0xf9dd)<<8))==ptr-35);
   printf("count=%02x ptr=%04x ",count-1,ptr-35);
  }
  else if(target==0x2a1a){assert(a==((37*cc+73*b+11)&255)&&bc==b*256+cc&&de==0xec16+35*cc&&hl==0x9abc);}
  else if(target==0x29f8){assert(a==((k*17+3)&255)&&bc==b*256+cc&&de==0x9000&&hl==0xf6f0);
   assert(memRd(c->mem,0xf6ee)==cc&&memRd(c->mem,0xf6ef)==b&&memRd(c->mem,0xf6f0)==a);
   assert(memRd(c->mem,0x9006)==15&&memRd(c->mem,0x9007)==oldattr&&memRd(c->mem,attr)==((~oldattr&0xc0)|15));
   printf("screen=%02x saved=%02x ",memRd(c->mem,attr),memRd(c->mem,0x9007));}
  else if(target==0x2e7b){assert(a==memRd(c->mem,0x9000+b)&&bc==b*256+cc&&de==0x9000&&hl==0x9000+b);}
  else assert(de==0x9000);
  printf("%04x T=%u A=%02x F=%02x BC=%04x DE=%04x HL=%04x\n",k,c->tickCount-t,a,cpu_get_flag(c->cpu),bc,de,hl);
 }
 assert(!memcmp(c->mem->romData,rom,sizeof rom));return 0;
}
