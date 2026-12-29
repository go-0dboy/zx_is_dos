/* Execute the exact existing #DC10 decoder on synthetic fixtures, no disk I/O. */
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include "spectrum.h"
#include "cpu/Z80/z80.h"
#include "croc_model.h"
static unsigned end;
static void wr(Computer*c,int a,int v){
 assert((a>=0x8000 && a<end)||(a>=0xefc0 && a<0xf000));
 stdMWr(c,a,v);
}
static void out(Computer*c,int p,int v){(void)c;(void)p;(void)v;abort();}
static int in(Computer*c,int p){(void)c;(void)p;abort();}
static unsigned file(Computer*c,const char*path,unsigned addr,unsigned limit){
 FILE*f=fopen(path,"rb");assert(f);
 unsigned n=0;int v;while((v=fgetc(f))!=EOF){assert(n<limit);memWr(c->mem,addr+n++,v);}
 fclose(f);return n;
}
int main(int argc,char**argv){
 assert(argc==4);
 Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);
 HardWare hw=*c->hw;hw.mapMem=croc_map;hw.out=out;hw.in=in;hw.mrd=stdMRd;hw.mwr=wr;c->hw=&hw;
 c->reg[510]=c->reg[511]=0;
 vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);
 compReset(c,RES_SHADOW);croc_page(c,0x7ffd,0x16);
 assert(file(c,argv[1],0xdc10,68)==68);
 unsigned len=file(c,argv[2],0x4000,0x4000);
 FILE*f=fopen(argv[3],"rb");assert(f);assert(!fseek(f,0,SEEK_END));unsigned n=ftell(f);rewind(f);
 assert(n&&n<=0x4000);end=0x8000+n;
 memWr(c->mem,0xeffe,0x00);memWr(c->mem,0xefff,0xf0);
 assert(cpu_set_reg(c->cpu,"SP",0xeffe)&&cpu_set_reg(c->cpu,"HL",0x4000)&&cpu_set_reg(c->cpu,"DE",0x8000));
 c->cpu->flgHALT=0;cpu_set_pc(c->cpu,0xdc10);
 unsigned count=0;while(cpu_get_pc(c->cpu)!=0xf000&&count<1000000){compExec(c);count++;}
 assert(count<1000000&&cpu_get_sp(c->cpu)==0xf000&&cpu_get_reg(c->cpu,"HL",NULL)==0x4000+len&&cpu_get_reg(c->cpu,"DE",NULL)==end);
 for(unsigned j=0;j<n;j++)assert(memRd(c->mem,0x8000+j)==fgetc(f));
 fclose(f);printf("raw=%u packed=%u steps=%u no I/O; exact output\n",n,len,count);
 return 0;
}
