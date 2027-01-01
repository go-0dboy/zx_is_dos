/* Observe original ProfROM. No ROM or ATA/FDC patches. Optional RTC fixture
 * routes the three CMOS ports to Xpeccy existing cmsRd/cmsWr/cmos_wr. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <assert.h>
#include "spectrum.h"
#include "cpu/Z80/z80.h"
#include "filetypes/filetypes.h"
static void (*baseout)(Computer*,int,int);
static int (*basein)(Computer*,int);
static unsigned reads,ids,fdcs,trace,cmds;
static int nemo,prev=-1,boot=1; static unsigned bootreads; static int rtc_fixture=-1,rtc_gate;
static unsigned char before[262144],rom[262144];
static int bank(Computer*c){MemPage*p=mem_get_page(c->mem,0);return p->type==MEM_ROM?p->num/64:-1;}
static void out(Computer*c,int p,int v){
 if((trace&&(p==0xeff7||p==0xdff7||p==0xbff7||p==0x1ffd||p==0x7ffd))||(boot&&(p==0xeff7||p==0xdff7||p==0xbff7)))printf("OUT %04x=%02x PC=%04x ROM=%d\n",p,v,cpu_get_pc(c->cpu),bank(c));
 if(trace&&c->flgBDI&&(p&255)==0x1f){fdcs++;printf("FDC %02x PC=%04x\n",v,cpu_get_pc(c->cpu));}
 int command=nemo?(!c->flgBDI&&!(p&6)&&(p&0xe0)==0xe0):(c->flgBDI&&p==0xffbe);
 if(boot&&command&&v==0x20){ATADev*d=c->ide->master;bootreads++;printf("BOOT_READ SC=%02x CYL=%04x HEAD=%02x PC=%04x ROM=%d\n",d->reg.sec,d->reg.cyl,d->reg.head,cpu_get_pc(c->cpu),bank(c));}
 if(trace&&command){ATADev*d=c->ide->master;cmds++; if(v==0x20)reads++; if(v==0xec)ids++;
  printf("ATA cmd=%02x SC=%02x CYL=%04x HEAD=%02x PC=%04x ROM=%d\n",v,d->reg.sec,d->reg.cyl,d->reg.head,cpu_get_pc(c->cpu),bank(c));
  assert(v==0x20||v==0xec||(v&0xf0)==0x10||v==0x91);
 }
 if(rtc_fixture>=0){if(p==0xeff7){rtc_gate=v&0x80;return;}if(rtc_gate&&p==0xdff7){cmos_wr(&c->cmos,CMOS_ADR,v);return;}if(rtc_gate&&p==0xbff7){cmsWr(c,v);return;}}
 baseout(c,p,v);
}
static int in(Computer*c,int p){int v=(rtc_fixture>=0&&rtc_gate&&p==0xbff7)?cmsRd(c):basein(c,p);if((trace||boot)&&p==0xbff7)printf("IN %04x=%02x PC=%04x ROM=%d\n",p,v,cpu_get_pc(c->cpu),bank(c));return v;}
static void step(Computer*c){int pc=cpu_get_pc(c->cpu),b=bank(c);if(trace&&(b!=prev||pc==0x0853||pc==0x0826||pc==0x5cbf||pc==0x3c98||pc==0x1e3d||pc==0x09fb||pc==0x094e||pc==0x3f13||pc==0x3d13)){
 printf("TRACE PC=%04x rom=%d dos=%d p1=%02x p7=%02x SP=%04x A=%02x BC=%04x DE=%04x HL=%04x\n",pc,b,c->flgDOS,c->p1FFD,c->p7FFD,cpu_get_sp(c->cpu),cpu_get_reg(c->cpu,"A",0),cpu_get_reg(c->cpu,"BC",0),cpu_get_reg(c->cpu,"DE",0),cpu_get_reg(c->cpu,"HL",0));prev=b;
 }compExec(c);}
static void tick(Computer*c,unsigned n){while(n--)step(c);}
int main(int argc,char**argv){setvbuf(stdout,NULL,_IOLBF,0);
 assert(argc==5);nemo=!strcmp(argv[3],"nemo");int direct=!strcmp(argv[4],"direct");
 Computer*c=compCreate();assert(compSetHardware(c,"Scorpion"));memSetSize(c->mem,MEM_256K,MEM_256K);
 FILE*f=fopen(argv[1],"rb");assert(f&&fread(rom,1,sizeof rom,f)==sizeof rom);fclose(f);memcpy(c->mem->romData,rom,sizeof rom);
 HardWare hw=*c->hw;basein=hw.in;baseout=hw.out;hw.in=in;hw.out=out;c->hw=&hw;
 vLayout lay={{448,320},{72,48},{64,32},{256,192},{0,0},64};comp_set_layout(c,&lay);
 difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,nemo?IDE_NEMO:IDE_SMUC);
 c->ide->master->type=IDE_ATA;c->ide->master->hasLBA=1;ideSetImage(c->ide,IDE_MASTER,argv[2]);assert(c->ide->master->file);fclose(c->ide->master->file);c->ide->master->file=fopen(argv[2],"rb");assert(c->ide->master->file);
  if(getenv("RTC_BOOT")){rtc_fixture=strtoul(getenv("RTC_BOOT"),0,0);assert(rtc_fixture<=255);c->cmos.data[0x0e]=rtc_fixture;}
 compReset(c,RES_128);comp_kbd_release(c);tick(c,3000000);
 c->keyb->map[1]&=~1;tick(c,100000);comp_kbd_release(c);tick(c,5000000);
 if(getenv("MONITOR")) {
  memWr(c->mem,0x8000,0xc3);memWr(c->mem,0x8001,0);memWr(c->mem,0x8002,0x80);cpu_set_pc(c->cpu,0x8000);c->flgNMIRQ=1;compExec(c);c->flgNMIRQ=0;tick(c,6000000);
  c->keyb->map[1]&=~16;tick(c,100000);comp_kbd_release(c);tick(c,500000);
  printf("MONITOR PC=%04x ROM=%d p1=%02x p7=%02x\n",cpu_get_pc(c->cpu),bank(c),c->p1FFD,c->p7FFD);
 }
 boot=0; printf("RTC_AFTER_BOOT=%02x enabled=%d\n",c->cmos.data[0x0e],rtc_fixture>=0); if(getenv("RTC")){rtc_fixture=strtoul(getenv("RTC"),0,0);assert(rtc_fixture<=255);c->cmos.data[0x0e]=rtc_fixture;}
 printf("BOOT_READS=%u\n",bootreads);
 printf("BOOT PC=%04x rom=%d DOS=%d P1=%02x P7=%02x IY=%04x\n",cpu_get_pc(c->cpu),bank(c),c->flgDOS,c->p1FFD,c->p7FFD,cpu_get_reg(c->cpu,"IY",0));
 if(getenv("BOOT_ONLY")) {assert(!memcmp(rom,c->mem->romData,sizeof rom));ideCloseFiles(c->ide);return 0;}
 const unsigned char code[]={0xcd,0x13,0x3d,0x76}, dcode[]={0xcf,0x81,0x76};
 for(unsigned i=0;i<(direct?sizeof dcode:sizeof code);i++)memWr(c->mem,0x8000+i,direct?dcode[i]:code[i]);
 for(int i=0;i<512;i++)memWr(c->mem,0x9000+i,0xcc);
 unsigned drive=getenv("DRIVE")?strtoul(getenv("DRIVE"),0,0):0;assert(drive<4);memWr(c->mem,0x5cf6,drive);memWr(c->mem,0x5cf7,0);
 if(getenv("SELECT")) {
  cpu_set_reg(c->cpu,"BC",direct?0x0028:0x0001);cpu_set_reg(c->cpu,"A",direct?0x80|drive:drive);cpu_set_reg(c->cpu,"SP",0x8ff0);cpu_set_pc(c->cpu,0x8000);trace=1;unsigned count=0;int select_end=direct?0x8002:0x8003;while(cpu_get_pc(c->cpu)!=select_end&&count++<2000000)step(c);printf("RTC_AFTER_SELECT=%02x enabled=%d\n",c->cmos.data[0x0e],rtc_fixture>=0);printf("SELECT drive=%u PC=%04x A=%02x F=%02x BC=%04x reads=%u\n",drive,cpu_get_pc(c->cpu),cpu_get_reg(c->cpu,"A",0),cpu_get_reg(c->cpu,"F",0),cpu_get_reg(c->cpu,"BC",0),reads);assert(cpu_get_pc(c->cpu)==select_end);trace=0;reads=ids=fdcs=cmds=0;
 }
 cpu_set_reg(c->cpu,"BC",0x0105);cpu_set_reg(c->cpu,"DE",getenv("SECTOR")?strtoul(getenv("SECTOR"),0,0):0x0008);cpu_set_reg(c->cpu,"HL",0x9000);cpu_set_reg(c->cpu,"SP",0x8ff0);cpu_set_reg(c->cpu,"A",0x80|drive);
 memcpy(before,c->mem->ramData,sizeof before);
 FILE*dump=fopen("boot-bank8.bin","wb"); assert(dump);fwrite(before+8*16384,1,16384,dump);fclose(dump);
 cpu_set_pc(c->cpu,0x8000);trace=1;unsigned n=0;int end=direct?0x8002:0x8003;
 while(cpu_get_pc(c->cpu)!=end&&n<2000000){step(c);n++;}
 printf("RETURN A=%02x F=%02x pc=%04x end=%04x BC=%04x reads=%u fdc=%u cmds=%u identify=%u steps=%u\n",cpu_get_reg(c->cpu,"A",0),cpu_get_reg(c->cpu,"F",0),cpu_get_pc(c->cpu),end,cpu_get_reg(c->cpu,"BC",0),reads,fdcs,cmds,ids,n);
 for(int b=0;b<16;b++){unsigned changed=0,lo=16384,hi=0;for(unsigned i=0;i<16384;i++)if(before[b*16384+i]!=c->mem->ramData[b*16384+i]){changed++;if(i<lo)lo=i;if(i>hi)hi=i;}if(changed)printf("RAM bank=%d changed=%u range=%04x..%04x\n",b,changed,lo,hi);}
 assert(!memcmp(rom,c->mem->romData,sizeof rom));f=fopen("reference-output.bin","wb");assert(f);for(int i=0;i<256;i++)fputc(memRd(c->mem,0x9000+i),f);fclose(f);ideCloseFiles(c->ide);return cpu_get_pc(c->cpu)!=end;
}
