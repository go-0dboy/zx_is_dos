#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
#include "spectrum.h"
#include "cpu/Z80/z80.h"
#include "croc_model.h"
static int nw,nr,inject; static unsigned long long cycles;
static void hwout(Computer*c,int p,int v){croc_out(c,p,v);if((p&255)==0xf0&&(v==0x20||v==0x21))nr++;if((p&255)==0xf0&&(v==0x30||v==0x31)){nw++;if(inject){c->ide->master->reg.state=0x51;c->ide->master->reg.err=4;c->ide->master->buf.mode=HDB_IDLE;inject=0;}}}
static void put(Computer*c,int a,int v){memWr(c->mem,a,v&255);memWr(c->mem,a+1,(v>>8)&255);}
static int get(Computer*c,int a){return memRd(c->mem,a)+256*memRd(c->mem,a+1);}
static int call(Computer*c,int pc,int hl,int de,int bc,int a){cpu_set_reg(c->cpu,"HL",hl);cpu_set_reg(c->cpu,"DE",de);cpu_set_reg(c->cpu,"BC",bc);cpu_set_reg(c->cpu,"A",a);cpu_set_flag(c->cpu,0);cpu_set_reg(c->cpu,"SP",0x7ef0);put(c,0x7ef0,0x7f00);cpu_set_pc(c->cpu,pc);long i=0;cycles=0;while(cpu_get_pc(c->cpu)!=0x7f00 && i<1000000){compExec(c);cycles+=c->cpu->t;i++;}if(i==1000000)return 2; if(cpu_get_sp(c->cpu)!=0x7ef2)return 3; return cpu_get_flag(c->cpu)&1;}
static void disk(Computer*c,int lba,int n,unsigned char*p){FILE*f=c->ide->master->file;assert(!fflush(f));assert(!fseek(f,4096L+lba*512L,SEEK_SET));assert(fread(p,512,n,f)==n);}
static void load(Computer*c,char*path,int base){unsigned char raw[4096];FILE*f=fopen(path,"rb");assert(f);int n=fread(raw,1,sizeof raw,f);fclose(f);int e=0;while(e+3<n&&memcmp(raw+e,"\xff\xff\xff\x0f",4))e++;assert(e+4<n);for(int i=0;i<e;i++)memWr(c->mem,base+i,raw[i]);put(c,base,get(c,base)+base-0x1000);for(int i=e+4;i<n;i+=2){int off=raw[i]+256*raw[i+1]-0x1000+1;assert(off>0&&off+1<e);int a=base+off;put(c,a,get(c,a)+base-0x1000);}assert(get(c,base)==base+0x29&&get(c,base+2)==base+0x87&&get(c,base+4)==base+0xc6);printf("base=%04x body=%d relocated=%d\n",base,e,(n-e-4)/2);}
int main(int argc,char**argv){assert(argc==4);Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);HardWare hw=*c->hw;hw.mapMem=croc_map;hw.out=hwout;hw.in=croc_in;c->hw=&hw;vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);c->ide->master->type=IDE_ATA;c->ide->master->hasLBA=1;ideSetImage(c->ide,IDE_MASTER,argv[2]);assert(c->ide->master->file);FILE*f=fopen(argv[3],"rb");assert(f&&fread(c->mem->romData,1,512*1024,f)==512*1024);fclose(f);compReset(c,RES_48);comp_kbd_release(c);for(long n=0;n<1500000;n++)compExec(c);
// Minimal RST #10 configuration service, NOT actual iS-DOS.
unsigned char shim[]={0xd9,0x21,0x00,0x70,0xd9,0xc9};for(int p=0;p<32;p++)memcpy(c->mem->romData+p*16384+0x10,shim,sizeof shim);for(int i=0;i<67;i++)memWr(c->mem,0x7000+i,0);memWr(c->mem,0x7042,0xc9);

int b=0xb000,cases[]={0,1,62,63,1022,1023,65528,65529};unsigned char orig[4096],want[4096],got[4096];
for(int mode=0;mode<2;mode++)for(int j=0;j<8;j++)for(int k=1;k<=7;k++){
 ideReset(c->ide);load(c,argv[1],b);memWr(c->mem,b+0x10,16);memWr(c->mem,b+0x11,32);put(c,b+0x22,1024);put(c,b+0x12,0);
 int init=call(c,get(c,b),0,0,0,0);if(init){printf("INITFAIL %d\n",init);return 1;}
 int blk=cases[j],off=(blk&1)*256,n=k*256,lba=blk/2,s=(off+n+511)/512;
 disk(c,lba,s,orig);memcpy(want,orig,s*512);
 for(int i=-1;i<=n;i++)memWr(c->mem,0x8000+i,0xa5);
 if(mode)for(int i=0;i<n;i++){want[off+i]=(i*37+blk*13+k)&255;memWr(c->mem,0x8000+i,want[off+i]);}
 int r0=nr,w0=nw;int rc=call(c,get(c,b+(mode?4:2)),0x8000,blk,k<<8,0);int status=c->ide->master->reg.state;unsigned long long ticks=cycles;int ok=!rc&&!(status&0xa9);
 if(mode){disk(c,lba,s,got);if(memcmp(want,got,s*512))ok=0;}else for(int i=0;i<n;i++)if(memRd(c->mem,0x8000+i)!=orig[off+i])ok=0;
 if(memRd(c->mem,0x7fff)!=0xa5||memRd(c->mem,0x8000+n)!=0xa5)ok=0;
 printf("CASE,%s,%d,%d,%d,%d,%02x,%d,%d,%llu\n",mode?"write":"read",blk,k,ok,rc,status,nr-r0,nw-w0,ticks);fflush(stdout);
 if(mode){ideReset(c->ide);FILE*f=c->ide->master->file;assert(!fseek(f,4096L+lba*512L,SEEK_SET));assert(fwrite(orig,512,s,f)==s);assert(!fflush(f));}
}
ideCloseFiles(c->ide);return 0;}
