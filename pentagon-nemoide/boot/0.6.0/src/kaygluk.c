#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
#include <string.h>
#include "spectrum.h"
#include "cpu/Z80/z80.h"
#include "croc_model.h"
static long outs[65536], reads[65536];static int logcnt,cmdcount;
static void dump(Computer*c,const char*p){FILE*f=fopen(p,"wb");fprintf(f,"P6\n256 192\n255\n");unsigned char*s=c->mem->ramData+c->vid->vidPage*16384;for(int y=0;y<192;y++)for(int x=0;x<256;x++){int b=s[((y&0xc0)<<5)|((y&7)<<8)|((y&0x38)<<2)|(x>>3)];int a=s[6144+(y>>3)*32+(x>>3)];int col=(b&(128>>(x&7)))?a&7:(a>>3)&7;int v=(a&64)?255:205;unsigned char rgb[3]={(col&2)?v:0,(col&4)?v:0,(col&1)?v:0};fwrite(rgb,1,3,f);}fclose(f);}
static int rd(int a,void*p){return ((unsigned char*)p)[a&16383];}
static void out(Computer*c,int p,int v){outs[p&65535]++;if((p&255)==0xf0 || p==0x1ffd || p==0x7ffd){if((p&255)==0xf0)cmdcount++;if((p&255)==0xf0 || p==0x1ffd || logcnt++<12)printf("OUT %04x %02x PC=%04x DOS=%d CHS=%04x/%02x/%02x\n",p,v,cpu_get_pc(c->cpu),c->flgDOS,c->ide->master->reg.cyl,c->ide->master->reg.head,c->ide->master->reg.sec);}croc_out(c,p,v);}
static int in(Computer*c,int p){reads[p&65535]++;return croc_in(c,p);}
static void tick(Computer*c,long n){for(long i=0;i<n;i++)compExec(c);}
static void report(Computer*c,const char*p){printf("%s PC=%04x SP=%04x DOS=%d ROM=%d P7FFD=%02x commands=%d\n",p,cpu_get_pc(c->cpu),cpu_get_sp(c->cpu),c->flgDOS,c->flgROM,c->p7FFD,cmdcount);printf("MARKER %02x PC=%04x HALT=%d ST=%02x\n",memRd(c->mem,0x7000),cpu_get_pc(c->cpu),c->cpu->flgHALT,c->ide->master->reg.state);dump(c,p);fflush(stdout);}
int main(int argc,char**argv){assert(argc>=4);Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);HardWare hw=*c->hw;hw.mapMem=croc_map;hw.out=out;hw.in=in;hw.mrd=stdMRd;c->hw=&hw;c->reg[510]=2;c->reg[511]=0;vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);c->ide->master->type=IDE_ATA;c->ide->master->hasLBA=1;FILE*f=fopen("/mnt/data/Pentagon1024zp_CE_MX29F004T.BIN","rb");assert(fread(c->mem->romData,1,524288,f)==524288);fclose(f);unsigned char rom[65536];f=fopen(argv[1],"rb");assert(f&&fread(rom,1,65536,f)==65536);fclose(f);int mask=atoi(argv[2]);for(int i=0;i<4;i++)if(mask&(1<<i))memcpy(c->mem->romData+2*65536+i*16384,rom+i*16384,16384);
if(getenv("DIS")){int bank=atoi(argv[3]);for(int a=0;a<16384;){char s[128];xMnem m=cpuDisasm(c->cpu,a,s,rd,c->mem->romData+bank*16384);printf("%04x %s\n",a,s);a+=m.len>0?m.len:1;}return 0;}
if(argc>4&&strcmp(argv[4],"none")){ideSetImage(c->ide,IDE_MASTER,argv[4]);assert(c->ide->master->file);}compReset(c,atoi(argv[3])?RES_128:RES_SHADOW);comp_kbd_release(c);tick(c,2000000);report(c,"start.ppm");if(argc>5)for(char*k=argv[5];*k;k++){if(*k=='d'){c->keyb->map[7]&=~1;c->keyb->map[3]&=~16;}if(*k=='u'){c->keyb->map[7]&=~1;c->keyb->map[3]&=~8;}if(*k=='e')c->keyb->map[1]&=~1;if(*k=='6')c->keyb->map[3]&=~16;if(*k=='7')c->keyb->map[3]&=~8;if(*k=='2')c->keyb->map[4]&=~2;tick(c,100000);comp_kbd_release(c);tick(c,2000000);char s[64];sprintf(s,"key%c.ppm",*k);report(c,s);}for(int i=0;i<65536;i++)if(outs[i] && ((i&255)==0xf0||i==0x1ffd||i==0x7ffd))printf("PORT %04x count %ld\n",i,outs[i]);ideCloseFiles(c->ide);return 0;}
