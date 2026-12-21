#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
#include <sys/stat.h>
#include <limits.h>
#include <unistd.h>
#include "spectrum.h"
#include "cpu/Z80/z80.h"
#include "croc_model.h"
#include "driver-symbols.h"
static unsigned long long ticks, read_ticks,write_ticks; static unsigned commands, ata_out; static int guarded;
static int nw,inject;
static unsigned writes,reads,ident;static int permit,fail_write;static unsigned allowed_lba;
static void hwout(Computer*c,int p,int v){
 if((p&255)==0xf0){
  ATADev*d=c->ide->master;unsigned lba=d->reg.sec+((unsigned)d->reg.cyl<<8)+((unsigned)(d->reg.head&15)<<24);
  commands++;
  if(v==0x30){if(!permit||lba!=allowed_lba||!(d->reg.head&HDF_LBA)||d->reg.head&HDF_DRV||d->reg.count!=1){fprintf(stderr,"BLOCK WRITE lba=%u expected=%u\n",lba,allowed_lba);exit(91);}writes++;}
  else if(v==0x20)reads++;
  else if(v==0xec)ident++;
  else {fprintf(stderr,"bad command %02x\n",v);exit(92);}
 }
 if((p&255)==0x10||(p&255)==0x11||(p&255)==0x30||(p&255)==0x50||(p&255)==0x70||(p&255)==0x90||(p&255)==0xb0||(p&255)==0xd0||(p&255)==0xf0||(p&255)==0xc8)ata_out++;
 croc_out(c,p,v);
 if((p&255)==0xf0&&v==0x30&&fail_write){c->ide->master->reg.state=0x51;c->ide->master->reg.err=4;c->ide->master->buf.mode=HDB_IDLE;fail_write=0;}
}
static void put(Computer*c,int a,int v){memWr(c->mem,a,v&255);memWr(c->mem,a+1,(v>>8)&255);}
static int get(Computer*c,int a){return memRd(c->mem,a)+256*memRd(c->mem,a+1);}
static int call(Computer*c,int pc,int hl,int de,int bc,int a){cpu_set_reg(c->cpu,"HL",hl);cpu_set_reg(c->cpu,"DE",de);cpu_set_reg(c->cpu,"BC",bc);cpu_set_reg(c->cpu,"A",a);cpu_set_flag(c->cpu,0);cpu_set_reg(c->cpu,"SP",0x7ef0);put(c,0x7ef0,0x7f00);cpu_set_pc(c->cpu,pc);long i=0;ticks=0;while(cpu_get_pc(c->cpu)!=0x7f00 && i<100000000){compExec(c);ticks+=c->cpu->t;i++;}if(i==100000000){fprintf(stderr,"timeout pc=%04x start=%04x status=%02x\n",cpu_get_pc(c->cpu),pc,c->ide->master->reg.state);abort();}assert(cpu_get_sp(c->cpu)==0x7ef2);return cpu_get_flag(c->cpu)&1;}
static void disk(Computer*c,int lba,int n,unsigned char*p){FILE*f=c->ide->master->file;assert(!fflush(f));assert(!fseek(f,512L+lba*512L,SEEK_SET));assert(fread(p,512,n,f)==n);}
static void load(Computer*c,char*path,int base){unsigned char raw[16384];FILE*f=fopen(path,"rb");assert(f);int n=fread(raw,1,sizeof raw,f);fclose(f);int e=0;while(e+3<n&&memcmp(raw+e,"\xff\xff\xff\x0f",4))e++;assert(e+4<n);for(int i=0;i<e;i++)memWr(c->mem,base+i,raw[i]);put(c,base,get(c,base)+base-0x1000);for(int i=e+4;i<n;i+=2){int off=raw[i]+256*raw[i+1]-0x1000+1;assert(off>0&&off+1<e);int a=base+off;put(c,a,get(c,a)+base-0x1000);}assert(get(c,base)==base+0x29&&get(c,base+2)==base+0x87&&get(c,base+4)==base+0xc6);printf("base=%04x body=%d relocated=%d\n",base,e,(n-e-4)/2);}

static void gate(const char*p){
 struct stat st;char real[PATH_MAX],cwd[PATH_MAX];const char*opt=getenv("LAB18_TEST");
 if(!opt||strcmp(opt,"YES")||lstat(p,&st)||!S_ISREG(st.st_mode)||st.st_nlink!=1||st.st_size!=256901632||!realpath(p,real)||!getcwd(cwd,sizeof cwd)||strncmp(real,cwd,strlen(cwd))||real[strlen(cwd)]!='/'||strstr(real,"/fixture")!=NULL||strcmp(real+strlen(real)-4,".hdi")){fprintf(stderr,"clone required\n");exit(96);}
}
static unsigned get32(Computer*c,int a){return (unsigned)get(c,a)|((unsigned)get(c,a+2)<<16);}
static void reject(Computer*c,int entry,int de,int bc,int a){
 unsigned before=commands,io=ata_out;assert(call(c,entry,0x8000,de,bc,a));assert(cpu_get_reg(c->cpu,"A",NULL)==7);assert(commands==before&&ata_out==io);
}
static void mapcheck(Computer*c,int b,int dev,unsigned lba,unsigned size,int slot,int state){
 int m=b+OFF_DEVICE_MAP+8*dev;
 printf("map dev=%d start=%u blocks=%u slot=%d state=%d\n",dev,get32(c,m),get(c,m+4),memRd(c->mem,m+6),memRd(c->mem,m+7));
 assert(get32(c,m)==lba&&get(c,m+4)==size&&memRd(c->mem,m+6)==slot&&memRd(c->mem,m+7)==state);
}
static void testdev(Computer*c,int b,int dev,unsigned start,unsigned size){
 unsigned init=get(c,b),rd=get(c,b+2),wr=get(c,b+4);assert(!call(c,init,0,0,0,dev));assert(!call(c,init,0,0,0,254));
 int cases[]={0,1,2,63,64,255,256,(int)size-2,(int)size-1};
 for(unsigned k=0;k<sizeof cases/sizeof*cases;k++){
  unsigned blk=cases[k],lba=start+blk/2,half=(blk&1)*256;
  unsigned char old[512],want[512],got[512];disk(c,lba,1,old);memcpy(want,old,512);
  for(int i=-1;i<=256;i++)memWr(c->mem,0x8000+i,0xa5);
  assert(!call(c,rd,0x8000,blk,256,0));
  for(int i=0;i<256;i++){assert(memRd(c->mem,0x8000+i)==old[half+i]);want[half+i]=(i*17+blk*7+dev)&255;memWr(c->mem,0x8000+i,want[half+i]);}
  assert(memRd(c->mem,0x7fff)==0xa5&&memRd(c->mem,0x8100)==0xa5);
  allowed_lba=lba;permit=1;
  assert(!call(c,wr,0x8000,blk,256,0));disk(c,lba,1,got);assert(!memcmp(want,got,512));
  for(int i=0;i<256;i++)memWr(c->mem,0x8000+i,old[half+i]);
  assert(!call(c,wr,0x8000,blk,256,0));permit=0;disk(c,lba,1,got);assert(!memcmp(old,got,512));
 }
 // multi-block cross physical boundary, read only
 unsigned char old[1024];disk(c,start+31,2,old);
 assert(!call(c,rd,0x8000,63,3<<8,0));for(int i=0;i<768;i++)assert(memRd(c->mem,0x8000+i)==old[256+i]);
 reject(c,rd,size,256,0);reject(c,wr,size,256,0);reject(c,rd,size-1,512,0);reject(c,wr,size-1,512,0);reject(c,rd,0,0,0);reject(c,wr,0,0,0);
 reject(c,rd,65535,512,0);reject(c,wr,65535,512,0);
 printf("device %d read/write/restore cases 9; multiblock read; boundary rejects PASS\n",dev);
}
int main(int argc,char**argv){assert(argc==5);gate(argv[2]);int mode=atoi(argv[4]);Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);HardWare hw=*c->hw;hw.mapMem=croc_map;hw.out=hwout;hw.in=croc_in;c->hw=&hw;vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);c->ide->master->type=IDE_ATA;c->ide->master->hasLBA=1;ideSetImage(c->ide,IDE_MASTER,argv[2]);assert(c->ide->master->file);FILE*f=fopen(argv[3],"rb");assert(f&&fread(c->mem->romData,1,512*1024,f)==512*1024);fclose(f);compReset(c,RES_48);comp_kbd_release(c);for(long n=0;n<1500000;n++)compExec(c);
 unsigned char shim[]={0xd9,0x21,0x00,0x70,0xd9,0xc9};for(int p=0;p<32;p++)memcpy(c->mem->romData+p*16384+0x10,shim,sizeof shim);for(int i=0;i<67;i++)memWr(c->mem,0x7000+i,0);memWr(c->mem,0x7042,0xc9);
 int bases[]={0x9800,0xb000,0xd000};int nb=(mode==1)?3:1;
 for(int i=0;i<nb;i++){
 int b=bases[i];load(c,argv[1],b);int init=get(c,b),rd=get(c,b+2),wr=get(c,b+4);
 reject(c,rd,0,256,0);reject(c,wr,0,256,0);reject(c,init,0,0,254);
 int fail=call(c,init,0,0,0,2);
 printf("init return=%d scan=%02x skipped=%u commands=%u\n",fail,memRd(c->mem,b+OFF_SCAN_STATE),memRd(c->mem,b+OFF_SKIPPED),commands);fflush(stdout);
 if(mode==4){assert(fail);reject(c,rd,0,256,0);reject(c,wr,0,256,0);continue;}
 assert(!fail&&memRd(c->mem,b+OFF_SCAN_STATE)==0xa5);mapcheck(c,b,2,1024,64512,1,1);
 if(mode==0){mapcheck(c,b,3,40960,4096,5,1);mapcheck(c,b,4,0,0,0,0);}
 if(mode==1||mode==3){mapcheck(c,b,3,38408,4096,4,mode==3?2:1);mapcheck(c,b,4,40960,4096,5,1);}
 if(mode==2){mapcheck(c,b,3,0,0,0,0);reject(c,init,0,0,3);reject(c,rd,0,256,0);}
 if(mode==1){testdev(c,b,3,38408,4096);testdev(c,b,4,40960,4096);}
 if(mode==0){testdev(c,b,3,40960,4096);}
 if(mode==3){testdev(c,b,3,38408,4096);}
 printf("legacy words: bpc=%d end=%d C=%d D=%d E=%d\n",get(c,b+0x22),get(c,b+0x24),get(c,b+0x16),get(c,b+0x18),get(c,b+0x1a));
 }
 printf("TOTAL READ=%u WRITE=%u IDENTIFY=%u\n",reads,writes,ident);ideCloseFiles(c->ide);return 0;}
