/* Native Z80 creator execution, inherited Lab16/Lab48 Crocodile mapping.
   Tests only independent synthetic HDI files. No ROM or HDD hardware writes. */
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
#include "ram-layout.h"
static int writes,reads,ids,data_bytes,allowed;
static unsigned target;
static int injected_read_error, injected_status;
static unsigned last_write_lba;
static unsigned root_order[4], root_count,last_read_lba;
static unsigned deny_write, deny_verify;
static unsigned flush_profile, flush_issued, flush_done, flush_busy, flush_fail, flush_status=0x41;
static int flush_active, flush_settled, flush_timeout, cache_loss;
static unsigned char before_sector[4][512];
static unsigned envnum(const char *key,unsigned fallback,int base){
 const char *v=getenv(key);return v?strtoul(v,NULL,base):fallback;
}
static int in(Computer*c,int p){
 if(injected_read_error&&p==0x80f0)return 0x41; /* DRDY | ERR */
 if(flush_active&&p==0x80f0){
  if(flush_timeout&&flush_issued==flush_fail)return 0x80;
  if(flush_busy){flush_busy--;return 0x80;}
  if(flush_issued==flush_fail)return flush_status;
  if(!flush_settled){
   FILE *f=c->ide->master->file;
   assert(!fflush(f)&&!fsync(fileno(f)));
   flush_done++;flush_settled=1;
   printf("FLUSH OK %u\n",flush_done);
  }
  return 0x50; /* DRDY | DSC, no BSY/DRQ/ERR/DF */
 }
 int actual=croc_in(c,p);
 if(getenv("MFS_STATUS00")&&p==0x80f0&&writes>0&&data_bytes==512*writes&&!injected_status){injected_status=1;puts("INJECT FINAL STATUS 00");return 0;}
 return actual;
}
static void out(Computer*c,int p,int v){
 if(p==0x8010||p==0x8011){assert(writes>0&&data_bytes<writes*512);data_bytes++;}
 if((p&255)==0xf0){
  ATADev*d=c->ide->master;
  if(v==0xe7){
   assert(allowed&&p==0x80f0&&!(d->reg.head&HDF_DRV));
   assert((flush_profile&0xd0)==0x50&&writes==flush_issued+1&&memRd(c->mem,0x4701)==writes);
   assert(flush_issued==flush_done&&last_read_lba==last_write_lba);
   flush_issued++;flush_busy=envnum("MFS_FLUSH_BUSY",9,10);
   flush_active=1;flush_settled=0;
   printf("FLUSH CMD %u\n",flush_issued);
   return; /* explicit harness model, not native Xpeccy implementation */
  }
  flush_active=0;
  if(v==0x30){
   unsigned lba=d->reg.sec+((unsigned)d->reg.cyl<<8)+((unsigned)(d->reg.head&15)<<24);
   assert(allowed&&p==0x80f0&&d->reg.count==1&&(d->reg.head&HDF_LBA)&&!(d->reg.head&HDF_DRV));
   if(root_count){
    assert(writes<root_count&&lba==root_order[writes]&&flush_done==writes);
    if(deny_write==writes+1){injected_read_error=1;printf("DENY WRITE LBA=%u\n",lba);return;}
   }else if(getenv("MFS_REPAIR_EXPECT"))assert(writes==0&&lba==0);
   else assert(writes<(target>1000?3:1)&&lba==(writes==2?32:target+writes));
   last_write_lba=lba;writes++;printf("WRITE LBA=%u\n",lba);
  } else if(v==0x20){
   reads++;
   last_read_lba=d->reg.sec+((unsigned)d->reg.cyl<<8)+((unsigned)(d->reg.head&15)<<24);
   if(root_count&&deny_verify&&writes==deny_verify){
    unsigned lba=d->reg.sec+((unsigned)d->reg.cyl<<8)+((unsigned)(d->reg.head&15)<<24);
    assert(lba==root_order[writes-1]);injected_read_error=1;printf("DENY VERIFY LBA=%u\n",lba);return;
   }
   if(getenv("MFS_TRACE_READS")||getenv("MFS_RECALC_FAIL_LBA")){
    unsigned lba=d->reg.sec+((unsigned)d->reg.cyl<<8)+((unsigned)(d->reg.head&15)<<24);
    assert(d->reg.count==1&&(d->reg.head&HDF_LBA)&&!(d->reg.head&HDF_DRV));
    printf("READ LBA=%u\n",lba);
    const char* fail=getenv("MFS_RECALC_FAIL_LBA");
    if(fail&&lba==strtoul(fail,NULL,10)){assert(!allowed&&getenv("MFS_TEST_RECALC"));injected_read_error=1;printf("INJECT ATA ERR LBA=%u\n",lba);}
   }
  }
  else if(v==0xec)ids++;
  else {fprintf(stderr,"Unexpected disk command %02x\n",v);exit(93);}
 }
 assert(!((p&255)==0x1f&&c->flgBDI));
 croc_out(c,p,v);
 if(p==0x80f0&&v==0xec){c->ide->master->buf.data[167]=flush_profile;c->ide->master->buf.data[213]=envnum("MFS_SECTOR_PROFILE",0,16); }
}
static unsigned get32(Computer*c,unsigned a){unsigned v=0;for(int i=0;i<4;i++)v|=(unsigned)memRd(c->mem,a+i)<<(8*i);return v;}
static void put32(Computer*c,unsigned a,unsigned v){for(int i=0;i<4;i++)memWr(c->mem,a+i,v>>(8*i));}
static void load(Computer*c,int addr,const char*path,int max){
 FILE*f=fopen(path,"rb");assert(f);int n=0,v;while((v=fgetc(f))!=EOF){assert(n<max);memWr(c->mem,addr+n++,v);}fclose(f);
}
int main(int argc,char**argv){
 /* creator common independent.hdi gap type KiB name confirm expected_start expected_end expected_write_lba */
 assert(argc==16);
 struct stat st;char path[PATH_MAX],cwd[PATH_MAX];
 assert(!lstat(argv[3],&st)&&S_ISREG(st.st_mode)&&st.st_nlink==1&&realpath(argv[3],path)&&getcwd(cwd,sizeof cwd)&&!strncmp(path,cwd,strlen(cwd))&&path[strlen(cwd)]=='/'&&!strcmp(path+strlen(path)-4,".hdi"));
 target=atoi(argv[11]);allowed=target!=0;assert(!allowed||atoi(argv[8]));
 const char *order=getenv("MFS_ROOT_ORDER"), *horder=getenv("MFS_H_ORDER");
 assert(!(order&&horder));
 if(order||horder){
  assert(allowed);
  if(horder){
   assert(sscanf(horder,"%u,%u,%u,%u",&root_order[0],&root_order[1],&root_order[2],&root_order[3])==4);
   assert(root_order[0]>=1024&&root_order[1]==root_order[0]+1&&root_order[2]==33&&root_order[3]==32);
   root_count=4;
  }else{
   assert(sscanf(order,"%u,%u",&root_order[0],&root_order[1])==2);
   assert((root_order[0]==32&&root_order[1]==33)||(root_order[0]==33&&root_order[1]==32)||(getenv("MFS_TEST_FORMAT")&&root_order[1]>=1024&&root_order[0]>root_order[1]&&root_order[0]-root_order[1]<=3)||(getenv("MFS_TEST_ACTIVE")&&(root_order[0]==32||root_order[0]==33)&&root_order[1]==0));
   root_count=2;
  }
  deny_write=envnum("MFS_DENY_WRITE",0,10);
  deny_verify=envnum("MFS_DENY_VERIFY",0,10);
  assert(deny_write<=root_count&&deny_verify<=root_count&&!(deny_write&&deny_verify));
 }
 flush_profile=envnum("MFS_FLUSH_PROFILE",0,16);
 flush_fail=envnum("MFS_DENY_FLUSH",0,10);flush_status=envnum("MFS_FLUSH_STATUS",0x41,16);
 flush_timeout=envnum("MFS_FLUSH_TIMEOUT",0,10)!=0;cache_loss=envnum("MFS_SIM_POWERLOSS",0,10)!=0;
 assert(flush_profile<=255&&flush_fail<=(root_count?root_count:3)&&flush_status<=255&&(!flush_timeout||flush_fail));
 if(cache_loss){
  assert(root_count&&flush_fail);
  FILE *f=fopen(path,"rb");assert(f);
  for(unsigned i=0;i<root_count;i++){
   assert(!fseek(f,(root_order[i]+1L)*512,SEEK_SET)&&fread(before_sector[i],512,1,f)==1);
  }
  fclose(f);
 }
 Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);
 HardWare hw=*c->hw;hw.mapMem=croc_map;hw.out=out;hw.in=in;hw.mrd=stdMRd;hw.mwr=stdMWr;c->hw=&hw;c->reg[510]=0;c->reg[511]=0;
 vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);
 difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);c->ide->master->type=IDE_ATA;c->ide->master->hasLBA=1;
 ideSetImage(c->ide,IDE_MASTER,path);assert(c->ide->master->file);
 if(!allowed){fclose(c->ide->master->file);c->ide->master->file=fopen(path,"rb");assert(c->ide->master->file);}
 compReset(c,RES_SHADOW);
 load(c,P_SHARED_BASE,argv[15],P_MENU_BASE-P_SHARED_BASE);load(c,P_HELPER_BASE,argv[12],P_EXTRA_BASE-P_HELPER_BASE);load(c,0x4000,argv[1],0x700);load(c,0x9400,argv[2],0x400);
 for(int i=0;i<64;i++)memWr(c->mem,0x4700+i,0);
 memWr(c->mem,0x4702,atoi(argv[5]));memWr(c->mem,0x4703,envnum("MFS_TEST_TRD_COUNT",1,10));memWr(c->mem,0x4704,atoi(argv[8])?0x59:0);memWr(c->mem,0x4705,atoi(argv[4]));
 put32(c,0x4706,atoi(argv[6]));assert(strlen(argv[7])<=6);for(int i=0;i<6;i++)memWr(c->mem,0x4710+i,i<strlen(argv[7])?argv[7][i]:32);
 put32(c,0x4718,atoi(argv[9]));put32(c,0x471c,atoi(argv[10]));
 put32(c,0x4720,atoi(argv[13]));put32(c,0x4724,atoi(argv[14]));
 c->cpu->flgHALT=0;cpu_set_pc(c->cpu,0x4000);
 if(getenv("MFS_TEST_RECALC")){
  const char *p=getenv("MFS_ACTIVE_BIN");char path_active[PATH_MAX];if(!p){assert(snprintf(path_active,sizeof path_active,"%s",argv[0])<(int)sizeof path_active);char *slash=strrchr(path_active,'/');assert(slash);strcpy(slash+1,"active.bin");p=path_active;}load(c,P_ACTIVE_BASE,p,P_OVERLAY_LIMIT-P_ACTIVE_BASE);
  if(allowed){assert(getenv("MFS_REPAIR_EXPECT"));memWr(c->mem,0xaa50,envnum("MFS_REPAIR_EXPECT",0,16));}
  memWr(c->mem,0x4716,3);
 }
 if(getenv("MFS_TEST_DELETE")||getenv("MFS_TEST_ACTIVE")||getenv("MFS_TEST_FORMAT")){
  int format=getenv("MFS_TEST_FORMAT")!=NULL;
  int active=getenv("MFS_TEST_ACTIVE")!=NULL;
  if(active||format){const char *p=getenv("MFS_ACTIVE_BIN");assert(p);load(c,P_ACTIVE_BASE,p,P_OVERLAY_LIMIT-P_ACTIVE_BASE);}
  unsigned slot=atoi(getenv(format?"MFS_TEST_FORMAT":active?"MFS_TEST_ACTIVE":"MFS_TEST_DELETE"));assert(slot<63);
  FILE *fp=fopen(path,"rb");assert(fp&&fseek(fp,33*512+16*slot,SEEK_SET)==0);
  for(int j=0;j<16;j++){int ch=fgetc(fp);assert(ch!=EOF);memWr(c->mem,0x4718+j,ch);}
  fclose(fp);memWr(c->mem,0x4716,format?6:active?4:2);memWr(c->mem,0x4717,slot);
 }
 int copy_preflight=getenv("MFS_TEST_COPY_PREFLIGHT")!=NULL;
 if(copy_preflight){
  assert(!allowed&&!getenv("MFS_TEST_DELETE")&&!getenv("MFS_TEST_RECALC"));
  memWr(c->mem,0x4702,1);memWr(c->mem,0x4703,0);memWr(c->mem,0x4704,0);memWr(c->mem,0xace6,0);
  FILE *fp=fopen(path,"rb");assert(fp&&fseek(fp,33*512+16,SEEK_SET)==0);
  for(int j=0;j<16;j++){int ch=fgetc(fp);assert(ch!=EOF);memWr(c->mem,0x4720+j,ch);}
  assert(fseek(fp,1025*512,SEEK_SET)==0);
  for(int j=0;j<16;j++){int ch=fgetc(fp);assert(ch!=EOF);memWr(c->mem,0x4730+j,ch);}
  fclose(fp);
 }
 long long n=0;
 while(n<160000000&&cpu_get_pc(c->cpu)!=(copy_preflight?0xa803:0xa800)){compExec(c);n++;}
 printf("IDENT capacity=%u geom=%u/%u/%u read-capacity=%u\n",c->ide->master->maxlba,c->ide->master->pass.cyls,c->ide->master->pass.hds,c->ide->master->pass.spt,get32(c,0x94cb));
 printf("GAPS=%u",memRd(c->mem,0x8200));for(int i=0;i<memRd(c->mem,0x8200);i++)printf(" %u:%u",get32(c,0x8000+i*8),get32(c,0x8004+i*8));puts("");
 printf("FLUSH issued=%u durable=%u\n",flush_issued,flush_done);
 printf("STATUS=%02x start=%u end=%u writes=%d verified=%d read=%d identify=%d steps=%lld\n",memRd(c->mem,0x4700),get32(c,0x4708),get32(c,0x470c),writes,memRd(c->mem,0x4701),reads,ids,n);
 assert(n<160000000&&data_bytes==writes*512);
 if(cache_loss){
  /* Model loss of whole unflushed sectors. Not a torn-sector or CF FTL model. */
  FILE *f=c->ide->master->file;
  for(unsigned i=flush_done;i<writes;i++){
   unsigned lba=root_order[i];
   assert(!fseek(f,(lba+1)*512,SEEK_SET)&&fwrite(before_sector[i],512,1,f)==1);
  }
  assert(!fflush(f)&&!fsync(fileno(f)));
 }
 ideCloseFiles(c->ide);return 0;
}
