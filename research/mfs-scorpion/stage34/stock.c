#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
#include <string.h>
#include "spectrum.h"
#include "cpu/Z80/z80.h"
#include "../stage22/croc_model.h"
static unsigned writes[64],reads[64],execs[64],r2[16384];
static void wr(Computer*c,int a,int v){xAdr p=mem_get_xadr(c->mem,a);if(p.type==MEM_RAM)writes[p.abs/16384]++;stdMWr(c,a,v);}
static int rd(Computer*c,int a,int m){xAdr p=mem_get_xadr(c->mem,a);if(p.type==MEM_RAM)(m?execs:reads)[p.abs/16384]++;else if(p.type==MEM_ROM&&p.abs/16384==2&&m)r2[p.abs%16384]++;return stdMRd(c,a,m);}
static unsigned char baseline[1048576];
static void load(void*b,int n,const char*p){FILE*f=fopen(p,"rb");assert(f&&fread(b,1,n,f)==n&&fgetc(f)==EOF);fclose(f);}
static int in(Computer*c,int p){return croc_in(c,p);}
static void out(Computer*c,int p,int v){if((p&255)==0xf0&&(v==0x30||v==0x31))abort();croc_out(c,p,v);}
static void ticks(Computer*c,int n){while(n--)compExec(c);}
static void state(Computer*c,const char*k){
 printf("STOCK %s PC=%04x SP=%04x P7=%02x DOS=%d ROM=%d\n",k,cpu_get_pc(c->cpu),cpu_get_sp(c->cpu),c->p7FFD,c->flgDOS,c->flgROM);
 for(unsigned bank=0;bank<64;bank++){
  unsigned diff=0;for(int j=0;j<16384;j++)diff+=baseline[bank*16384+j]!=c->mem->ramData[bank*16384+j];
  if(diff||writes[bank]||reads[bank]||execs[bank])printf("BANK %u changed=%u writes=%u data_reads=%u exec=%u\n",bank,diff,writes[bank],reads[bank],execs[bank]);
 }
 printf("PATH 17ea=%u 18c8=%u 2317=%u 2333=%u 0985=%u\n",r2[0x17ea],r2[0x18c8],r2[0x2317],r2[0x2333],r2[0x985]);
 memset(writes,0,sizeof writes);memset(reads,0,sizeof reads);memset(execs,0,sizeof execs);memset(r2,0,sizeof r2);
 memcpy(baseline,c->mem->ramData,sizeof baseline);
}
int main(int argc,char**argv){
 assert(argc>=3);
 Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);
 load(c->mem->romData,524288,argv[1]);load(c->mem->romData,65536,argv[2]);
 HardWare hw=*c->hw;hw.mapMem=croc_map;hw.out=out;hw.in=in;hw.mrd=rd;hw.mwr=wr;c->hw=&hw;
 c->reg[510]=0;c->reg[511]=0;
 difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);c->ide->master->type=IDE_ATA;c->ide->master->hasLBA=1;
 vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);
 compReset(c,RES_SHADOW);
 comp_kbd_release(c);memcpy(baseline,c->mem->ramData,sizeof baseline);
 ticks(c,2000000);state(c,"menu");
 if(argc>3){
  for(const char*k=argv[3];*k;k++){
   if(*k=='d'){c->keyb->map[7]&=~1;c->keyb->map[3]&=~16;}
   if(*k=='P'){
    unsigned e=memRd(c->mem,0x5c59)+256*memRd(c->mem,0x5c5a);
    if(e<0x5ccb||e>=0xfa00){printf("PLAY no editor buffer=%04x\n",e);continue;}
    const unsigned char line[]={0xa4,32,34,'c',34,13,0x80};
    for(unsigned j=0;j<sizeof line;j++)memWr(c->mem,e+j,line[j]);
    int vars[]={0x5c5b,0x5c61,0x5c63,0x5c65};
    for(int j=0;j<4;j++){unsigned v=e+(j?sizeof line:sizeof line-2);memWr(c->mem,vars[j],v&255);memWr(c->mem,vars[j]+1,v>>8);}
    c->keyb->map[1]&=~1;ticks(c,150000);comp_kbd_release(c);ticks(c,2000000);state(c,"PLAY");
    printf("EDITOR err=%02x edit=%04x\n",memRd(c->mem,0x5c3a),e);continue;
   }
   if(*k=='e')c->keyb->map[1]&=~1;
   ticks(c,100000);comp_kbd_release(c);ticks(c,2000000);state(c,(char[2]){*k,0});
  }
 }
 return 0;
}
