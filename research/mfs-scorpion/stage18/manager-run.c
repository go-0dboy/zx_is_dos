/* Lab16 native Pentagon headless with independent exact write schedule guard.
   All media are ordinary lab files. Host only supplies inputs and observes I/O. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <assert.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>
#include <limits.h>
#include "spectrum.h"
#include "filetypes/filetypes.h"
#include "cpu/Z80/z80.h"
#include "croc_model.h"
static int active,confirmed,write_count,read_count,ident_count,write_limit,fail_at,corrupt_at,fail_pending,corrupt_pending,corrupt_used;
static unsigned plan[3],writes[3];
static void load(const char *p,unsigned char *dst,size_t n){FILE*f=fopen(p,"rb");assert(f&&fread(dst,1,n,f)==n);fclose(f);}
static void out(Computer*c,int p,int v){
 if(active&&c->flgBDI&&(p&255)==0x1f){fprintf(stderr,"Unexpected FDC command\n");exit(91);}
 if((p&255)==0xf0){
  ATADev*d=c->ide->master;
  if(v==0x30||v==0x31){
   unsigned lba=d->reg.sec+((unsigned)d->reg.cyl<<8)+((unsigned)(d->reg.head&15)<<24);
   if(!active||!confirmed||v!=0x30||!(d->reg.head&HDF_LBA)||(d->reg.head&HDF_DRV)||d->reg.count!=1||write_count>=write_limit||lba!=plan[write_count]){
    fprintf(stderr,"Blocked ATA write LBA=%u n=%d head=%02x PC=%04x\n",lba,d->reg.count,d->reg.head,cpu_get_pc(c->cpu));exit(92);
   }
   writes[write_count++]=lba;printf("WRITE LBA=%u\n",lba);fflush(stdout);
   if(fail_at==write_count)fail_pending=1;
  }else if(v==0x20||v==0x21){
   read_count++;
   if(write_count>0&&write_count==corrupt_at&&!corrupt_used){corrupt_pending=1;corrupt_used=1;}
  }else if(v==0xec)ident_count++;
  else {fprintf(stderr,"Unexpected ATA cmd=%02x\n",v);exit(93);}
 }
 croc_out(c,p,v);
}
static int in(Computer*c,int p){
 int ret=croc_in(c,p);
 if(fail_pending&&(p&255)==0xf0)return 0x51;
 if(corrupt_pending&&(p&255)==0x10){corrupt_pending=0;return ret^1;}
 return ret;
}
static void tick(Computer*c,int n){for(int i=0;i<n;i++)compExec(c);}
static void key(Computer*c,char k){if(k=='d'){c->keyb->map[7]&=~1;c->keyb->map[3]&=~16;}if(k=='e')c->keyb->map[1]&=~1;tick(c,100000);comp_kbd_release(c);tick(c,2000000);}
static void image_gate(const char *p){
 struct stat st,base;char path[PATH_MAX],cwd[PATH_MAX];
 const char *opt=getenv("LAB18_WRITE");
 if(lstat(p,&st)||!S_ISREG(st.st_mode)||st.st_size!=256901632LL||st.st_nlink!=1
  ||!opt||strcmp(opt,"YES")||!realpath(p,path)||!getcwd(cwd,sizeof cwd)
  ||strncmp(path,cwd,strlen(cwd))||path[strlen(cwd)]!='/'||strlen(path)<4||strcmp(path+strlen(path)-4,".hdi")
  ||stat("../stage14/reproduced/disk02.hdi",&base)||(st.st_dev==base.st_dev&&st.st_ino==base.st_ino)){
  fprintf(stderr,"IMAGE GATE: regular independent Lab16 HDI clone required\n");exit(96);
 }
}
static unsigned get32(Computer*c,unsigned a){return (unsigned)memRd(c->mem,a)|((unsigned)memRd(c->mem,a+1)<<8)|((unsigned)memRd(c->mem,a+2)<<16)|((unsigned)memRd(c->mem,a+3)<<24);}
int main(int argc,char**argv){
 /* rom512 target64 clone.hdi probe.bin type diskcount KiB name confirm [LBA schedule...] */
 assert(argc>=10&&argc<=13);
 confirmed=atoi(argv[9])==1;write_limit=argc-10;
 for(int i=0;i<write_limit;i++)plan[i]=strtoul(argv[10+i],NULL,10);
 if(confirmed||write_limit)exit(96);
 image_gate(argv[3]);
 fail_at=getenv("FAIL_WRITE")?atoi(getenv("FAIL_WRITE")):0;
 corrupt_at=getenv("FAIL_READBACK")?atoi(getenv("FAIL_READBACK")):0;
 Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);
 HardWare hw=*c->hw;hw.mapMem=croc_map;hw.out=out;hw.in=in;hw.mrd=stdMRd;hw.mwr=stdMWr;c->hw=&hw;c->reg[510]=0;c->reg[511]=0;
 vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);
 difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);c->ide->master->type=IDE_ATA;c->ide->master->hasLBA=1;
 load(argv[1],c->mem->romData,524288);load(argv[2],c->mem->romData,65536);
 ideSetImage(c->ide,IDE_MASTER,argv[3]);assert(c->ide->master->file);
 if(!confirmed){fclose(c->ide->master->file);c->ide->master->file=fopen(argv[3],"rb");assert(c->ide->master->file);}
 compReset(c,RES_SHADOW);
 comp_kbd_release(c);tick(c,2000000);key(c,'d');key(c,'e');tick(c,4000000);
 printf("TRDOS READY PC=%04x SP=%04x DOS=%d P7=%02x\n",cpu_get_pc(c->cpu),cpu_get_sp(c->cpu),c->flgDOS,c->p7FFD);
 FILE*f=fopen(argv[4],"rb");assert(f);int i=0,b;while((b=fgetc(f))!=EOF){assert(i<4096);memWr(c->mem,0x8000+i++,b);}fclose(f);
 for(int j=0;j<32;j++)memWr(c->mem,0x9000+j,0);
 memWr(c->mem,0x9002,atoi(argv[5]));memWr(c->mem,0x9003,atoi(argv[6]));memWr(c->mem,0x9004,confirmed?0x59:0);
 unsigned sz=atoi(argv[7]);memWr(c->mem,0x9006,sz&255);memWr(c->mem,0x9007,(sz>>8)&255);
 assert(strlen(argv[8])<=6);for(int j=0;j<6;j++)memWr(c->mem,0x9010+j,j<strlen(argv[8])?argv[8][j]:32);
 static unsigned char before[0x2500];for(int j=0;j<0x2500;j++)before[j]=memRd(c->mem,0x5b00+j);
 c->cpu->flgHALT=0;cpu_set_pc(c->cpu,0x8000);active=1;
 long long n=0,limit=1500000000LL;
 while(n<limit&&!c->cpu->flgHALT){compExec(c);n++;}
 int diff=0;for(int j=0;j<0x2500;j++)diff+=before[j]!=memRd(c->mem,0x5b00+j);
 printf("ENDED steps=%lld status=%02x SKIPPED=%d SP=%04x rango=%u..%u SYSTEM_RAM_DIFF=%d\n",n,memRd(c->mem,0x9000),memRd(c->mem,0x9001),cpu_get_sp(c->cpu),get32(c,0x9008),get32(c,0x900c),diff);
 for(int i=0;i<8;i++){unsigned a=0x9010+i*8;printf("MAP %c LBA=%u BLOCKS=%u SLOT=%u STATE=%u\n",65+i,get32(c,a),memRd(c->mem,a+4)+256*memRd(c->mem,a+5),memRd(c->mem,a+6),memRd(c->mem,a+7));}
 printf("ATA READ=%d IDENTIFY=%d WRITE=%d\n",read_count,ident_count,write_count);ideCloseFiles(c->ide);
 return n>=limit?94:0;
}
