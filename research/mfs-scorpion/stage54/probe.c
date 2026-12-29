/* Read-only standalone probe; guest code injected only after stock boot. */
#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
#include <string.h>
#include "spectrum.h"
#include "cpu/Z80/z80.h"
#include "filetypes/filetypes.h"
#include "croc_model.h"
static unsigned cmds,reads,bytes,armed,stall;
static void out(Computer*c,int p,int v){
 if(armed&&c->flgBDI&&(p&255)==0x1f){
  cmds++; printf("FDC cmd=%02x\n",v);
  assert(v==0x0b||v==0xd0||v==0x82);
  if(v==0x82)reads++;
 }
 assert(!armed||!((p&255)==0xf0));
 croc_out(c,p,v);
}
static int in(Computer*c,int p){int v=croc_in(c,p);if(armed&&(p&255)==0x7f&&c->flgBDI)bytes++;if(armed&&stall&&bytes>=8&&c->flgBDI&&(p&255)==0xff)return 0;return v;}
static void wr(Computer*c,int a,int v){
 if(armed&&!(a>=0xa000&&a<0xb000)&&!(a>=0xbf00&&a<0xbff0)&&!(a>=0x9000&&a<0x9005)){
  fprintf(stderr,"unexpected RAM write %04x PC=%04x\n",a,cpu_get_pc(c->cpu));exit(92);
 }
 stdMWr(c,a,v);
}
static void file(const char*p,unsigned char*b,size_t n){FILE*f=fopen(p,"rb");assert(f&&fread(b,1,n,f)==n&&fgetc(f)==EOF);fclose(f);}
int main(int argc,char**argv){
 assert(argc==6);static unsigned char rom[524288],disk[655360];
 file(argv[1],rom,sizeof rom);file(argv[2],rom,65536);file(argv[3],disk,sizeof disk);
 Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);
 memcpy(c->mem->romData,rom,sizeof rom);
 HardWare h=*c->hw;h.mapMem=croc_map;h.out=out;h.in=in;h.mrd=stdMRd;h.mwr=wr;c->hw=&h;c->reg[510]=c->reg[511]=0;
 vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);
 difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);c->ide->master->type=IDE_ATA;c->ide->master->hasLBA=1;compSetBaseFrq(c,3.5);compSetTurbo(c,1);
 compReset(c,RES_SHADOW);assert(loadTRD(c,argv[3],0)==ERR_OK);
 c->dif->fdc->flop[0]->protect=1;
 for(int i=0;i<2000000;i++)compExec(c);
 printf("BOOT PC=%04x P7=%02x\n",cpu_get_pc(c->cpu),c->p7FFD);
 stall=!strcmp(argv[5],"stall");
 if(!strcmp(argv[5],"missing"))flp_eject(c->dif->fdc->flop[0]);
 if(!strcmp(argv[5],"long")){char data[8192];memset(data,0x33,sizeof data);assert(flp_format_trk(c->dif->fdc->flop[0],0,8,512,data));}
 FILE*f=fopen(argv[4],"rb");assert(f);int b,a=0x8000;while((b=fgetc(f))!=EOF)memWr(c->mem,a++,b);fclose(f);
 // Native ROM1 selected via standard 3Dxx M1, no firmware modification.
 croc_page(c,0x7ffd,0x10);memWr(c->mem,0x9001,getenv("DIRECT")?2:getenv("BURST")?1:0);
 for(a=0xa000;a<0xb000;a++)memWr(c->mem,a,0xcc);
 cpu_set_pc(c->cpu,0x8000);c->cpu->flgHALT=0;
 armed=1;unsigned long n=0;
 while(n<2000000&&!c->cpu->flgHALT){compExec(c);n++;}
 unsigned len=memRd(c->mem,0x9002)+256*memRd(c->mem,0x9003),status=memRd(c->mem,0x9000);
 unsigned diff=0;for(int i=0;i<(getenv("DIRECT")?4096:256);i++)diff+=memRd(c->mem,0xa000+i)!=disk[i];
 assert(!memcmp(c->mem->romData,rom,sizeof rom));
 printf("STATUS=%02x reason=%u len=%u data_reads=%u FDC_read=%u cmds=%u diff=%u halted=%u steps=%lu freq=%.1f turbo=%.1f ROM_DIFF=0\n",status,memRd(c->mem,0x9004),len,bytes,reads,cmds,diff,c->cpu->flgHALT,n,c->cpuFrq,c->frqMul);
 return 0;
}
