/* The host drives the real reset/menu and injects a standalone Z80 probe.
 * FDD and ATA I/O are performed by the Z80 and observed by the host. */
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
static int active,allow_write,cmd_write,cmd_read,cmd_ident,fdc_cmd,fdc_read,fdc_write;
static unsigned bounds_lo,bounds_hi,write_next;
static int max_writes,fail_at_write,fail_readback_at,fail_pending,corrupt_pending,bios_active,bios_return,bios_calls,bios_aborted;static unsigned char bios_writes[65536];static unsigned long long bios_non_screen;static unsigned char expected[655360];
static long long steps;
static int fdd_authorized,write_driver,fd_data_out;
static const char *fdd_fault;
static int fdd_calls, fd_port_in, fd_data_in, driver_active, force_cmd, max_driver_steps;
static unsigned char baseline_ram[65536], driver_writes[65536], zero_track[4096];
static long long driver_start;
static void load(const char *p,unsigned char *dst,size_t n){FILE*f=fopen(p,"rb");assert(f&&fread(dst,1,n,f)==n);fclose(f);}
static int isa_ata(int p){return(p&255)==0xf0;}
static void out(Computer*c,int p,int v){
 if(active&&c->flgBDI&&(p&255)==0x1f){
  fdc_cmd++;if((v&0xe0)==0x80)fdc_read++; if((v&0xf0)==0xd0)force_cmd++;
  if((v&0xe0)==0xa0||(v&0xf0)==0xf0){
    FDC*d=c->dif->fdc;
    int linear=d->trk*2+d->side, expected_track=fdc_write/16, expected_sec=fdc_write%16+1;
    if(!fdd_authorized||!driver_active||!write_driver||fdc_write>=2560
      ||v!=(d->side?0xaa:0xa2)||d->flp!=d->flop[0]||linear!=expected_track||d->sec!=expected_sec||d->flp->protect){
      fprintf(stderr,"FDC write blocked cmd=%02x track=%d sec=%d expected=%d/%d\n",v,linear,d->sec,expected_track,expected_sec);exit(91);
    }
    fdc_write++;
  }
 }
 if(active&&c->flgBDI&&write_driver&&(p&255)==0x7f)fd_data_out++;
 if(isa_ata(p)){
  if(v==0x30||v==0x31){
   ATADev*d=c->ide->master;
   unsigned lba=d->reg.sec+((unsigned)d->reg.cyl<<8)+((unsigned)(d->reg.head&15)<<24);
   if(!active||!allow_write||v!=0x30||!(d->reg.head&HDF_LBA)||(d->reg.head&16)||d->reg.count!=1||lba<bounds_lo||lba>=bounds_hi||lba!=write_next||cmd_write>=max_writes){
    fprintf(stderr,"Blocked ATA write LBA=%u n=%d head=%02x PC=%04x\n",lba,d->reg.count,d->reg.head,cpu_get_pc(c->cpu));exit(92);
   }
   write_next++;cmd_write++;printf("WRITE LBA=%u PC=%04x\n",lba,cpu_get_pc(c->cpu));if(fail_at_write==cmd_write)fail_pending=1;
  } else if(v==0x20||v==0x21){
   cmd_read++;
   if(active&&cmd_read>6){
     ATADev*d=c->ide->master;unsigned lba=d->reg.sec+((unsigned)d->reg.cyl<<8)+((unsigned)(d->reg.head&15)<<24);
     if(v!=0x20||!(d->reg.head&HDF_LBA)||(d->reg.head&16)||d->reg.count!=1||lba!=bounds_lo+(unsigned)(cmd_read-7)||lba>=bounds_hi){
       fprintf(stderr,"Blocked unexpected HDD payload read LBA=%u n=%d\n",lba,cmd_read);exit(99);
     }
     printf("READ DATA LBA=%u\n",lba);
   }
   if(cmd_write>0&&cmd_write==fail_readback_at)corrupt_pending=1;
  }
  else if(v==0xec)cmd_ident++;
  else {fprintf(stderr,"ATA unexpected cmd=%02x\n",v);exit(93);}
 }
 croc_out(c,p,v);
}
static int in(Computer*c,int p){
 int ret=croc_in(c,p);
 if(active&&c->flgBDI&&driver_active){
   if((p&255)==0x7f){
     fd_data_in++;
     if(fdd_fault&&!strcmp(fdd_fault,"VERIFY_CORRUPT")&&fdd_calls==3&&fd_data_in==4097)ret^=1;
   }
   if((p&255)==0xff){fd_port_in++;
     if(fdd_fault&&!strcmp(fdd_fault,"PRE_READ_TRACK1")&&fdd_calls==4)return ret&0x3f;
     if(fdd_fault&&(!strcmp(fdd_fault,"NO_IRQ_DRQ")||(!strcmp(fdd_fault,"NO_DATA_SIGNALS")&&fdc_read>=1)))return ret&0x3f;
     if(fdd_fault&&!strcmp(fdd_fault,"NO_END_IRQ")&&fdc_read==1&&fd_data_in>=256)return ret&0x7f;
     if(fdd_fault&&!strcmp(fdd_fault,"EARLY_IRQ")&&fdc_read==1)return 0x80;
     if(fdd_fault&&!strcmp(fdd_fault,"EXTRA_DRQ")&&fdc_read==1&&fd_data_in>=256)return 0x40;
   }
   if((p&255)==0x1f&&fdd_fault&&!strcmp(fdd_fault,"STUCK_BUSY"))return ret|1;
 }
 if(fail_pending&&(p&255)==0xf0)return 0x51;
 if(corrupt_pending&&(p&255)==0x10){corrupt_pending=0;return ret^1;}
 return ret;
}
static void watch_write(Computer*c,int addr,int val) {
 if(driver_active){
   driver_writes[addr&65535]=1;
   if(!((addr>=0xa000&&addr<0xb000)||(addr>=0xc000&&addr<0xd000)||(addr>=0xbfc0&&addr<0xbff0))){
    fprintf(stderr,"DRIVER BAD RAM WRITE %04x PC=%04x\n",addr,cpu_get_pc(c->cpu));exit(97);
   }
 }
 if(bios_active) {
   bios_writes[addr&65535]=1;
   if(addr<0x4000||addr>=0x5b00)bios_non_screen++;
   if(addr>=0x8000&&addr<0xa000){fprintf(stderr,"BIOS touched protected code/state RAM %04x PC=%04x ATA_WRITE=%d\n",addr,cpu_get_pc(c->cpu),cmd_write);exit(95);}
 }
 stdMWr(c,addr,val);
}
static void tick(Computer*c,long n){for(long i=0;i<n;i++){compExec(c);steps++;}}
static void key(Computer*c,char k){if(k=='d'){c->keyb->map[7]&=~1;c->keyb->map[3]&=~16;}if(k=='e')c->keyb->map[1]&=~1;tick(c,100000);comp_kbd_release(c);tick(c,2000000);}
static void api(Computer*c,int drive,int track,int sector,int n,int op){
 unsigned char code[]={0xf3,0x31,0xf0,0xbf,0x3e,drive,0x01,op,n,0x11,sector,track,0x21,0x00,0xa0,0xcd,0x13,0x3d,0x76};
 for(int j=0;j<sizeof code;j++)memWr(c->mem,0x9000+j,code[j]);
 c->cpu->flgHALT=0;cpu_set_pc(c->cpu,0x9000);
 long t=0;while(cpu_get_pc(c->cpu)!=0x9012&&t<30000000){compExec(c);t++;}
 printf("API op=%d track=%d sector=%d count=%d steps=%ld PC=%04x SP=%04x A=%02x F=%02x BC=%04x DE=%04x HL=%04x DOS=%d P7=%02x err=%02x\n",op,track,sector,n,t,cpu_get_pc(c->cpu),cpu_get_sp(c->cpu),cpu_get_reg(c->cpu,"A",NULL),cpu_get_flag(c->cpu),cpu_get_reg(c->cpu,"BC",NULL),cpu_get_reg(c->cpu,"DE",NULL),cpu_get_reg(c->cpu,"HL",NULL),c->flgDOS,c->p7FFD,memRd(c->mem,0x5d0f));fflush(stdout);
 assert(t<30000000);
}
/* Prevent accidentally using devices, symlinks, original or hardlinked HDD.
 * Write tests only accept generated regular .hdi clones under stage14 cwd. */
static void image_gate(const char *p,int writable) {
 if(!strcmp(p,"none")){if(writable)exit(96);return;}
 struct stat st,base;
 if(lstat(p,&st)||!S_ISREG(st.st_mode)||st.st_size!=256901632LL){
  fprintf(stderr,"IMAGE GATE: regular 256901632-byte lab HDI required\n");exit(96);
 }
 if(!writable)return;
 char path[PATH_MAX],cwd[PATH_MAX];
 const char *opt=getenv("LAB14_WRITE");
 if(!opt||strcmp(opt,"YES")||!realpath(p,path)||!getcwd(cwd,sizeof cwd)
    ||strncmp(path,cwd,strlen(cwd))||path[strlen(cwd)]!='/'
    ||stat("../stage11/boot.hdi",&base)|| (st.st_dev==base.st_dev&&st.st_ino==base.st_ino)
    ||st.st_nlink!=1||strlen(path)<4||strcmp(path+strlen(path)-4,".hdi")){
  fprintf(stderr,"IMAGE GATE: require explicit authorization, independent clone inside stage14 and no hardlinks\n");exit(96);
 }
}
static void floppy_gate(const char *p){
 if(!strcmp(p,"none"))return; // missing-medium test; never saved
 struct stat st,base;
 char path[PATH_MAX],cwd[PATH_MAX];
 const char *opt=getenv("LAB15_FDD_WRITE");
 if(lstat(p,&st)||!S_ISREG(st.st_mode)||st.st_nlink!=1||st.st_size!=655360
   ||!opt||strcmp(opt,"YES")||!realpath(p,path)||!getcwd(cwd,sizeof cwd)
   ||strncmp(path,cwd,strlen(cwd))||path[strlen(cwd)]!='/'
   ||strlen(path)<4||strcmp(path+strlen(path)-4,".trd")
   ||stat("blank.trd",&base)||(st.st_dev==base.st_dev&&st.st_ino==base.st_ino)){
   fprintf(stderr,"FLOPPY GATE: regular independent .trd clone in stage15 required\n");exit(96);
 }
}
int main(int argc,char**argv){
 /* rom512 target64 hdi floppy probe.bin|- slot_collection slot_disk [max writes] */
 assert(argc>=8);fdd_authorized=argc>8&&atoi(argv[8])==1;
 allow_write=0;max_writes=0;image_gate(argv[3],0);if(fdd_authorized)floppy_gate(argv[4]);Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);
 HardWare hw=*c->hw;hw.mapMem=croc_map;hw.out=out;hw.in=in;hw.mrd=stdMRd;hw.mwr=watch_write;c->hw=&hw;c->reg[510]=0;c->reg[511]=0;
 vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);
 difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);c->ide->master->type=IDE_ATA;c->ide->master->hasLBA=1;
 load(argv[1],c->mem->romData,524288);load(argv[2],c->mem->romData,65536);
 if(strcmp(argv[3],"none")){ideSetImage(c->ide,IDE_MASTER,argv[3]);assert(c->ide->master->file);}
 fdd_fault=getenv("FDD_FAULT");fail_at_write=getenv("FAIL_WRITE")?atoi(getenv("FAIL_WRITE")):0;fail_readback_at=getenv("FAIL_READBACK")?atoi(getenv("FAIL_READBACK")):0;
 if(c->ide->master->file&&!allow_write){fclose(c->ide->master->file);c->ide->master->file=fopen(argv[3],"rb");assert(c->ide->master->file);}
 bounds_lo=getenv("BOUND_LO")?strtoul(getenv("BOUND_LO"),NULL,0):33283;bounds_hi=bounds_lo+1280;write_next=bounds_lo;
 compReset(c,RES_SHADOW);
 if(strcmp(argv[4],"none")){assert(loadTRD(c,argv[4],0)==ERR_OK);load(argv[4],expected,sizeof expected);c->dif->fdc->flop[0]->protect=!fdd_authorized||getenv("FDD_PROTECT")!=NULL;}
 comp_kbd_release(c);tick(c,2000000);key(c,'d');key(c,'e');tick(c,4000000);
 printf("TRDOS READY PC=%04x SP=%04x DOS=%d BDI=%d P7=%02x\n",cpu_get_pc(c->cpu),cpu_get_sp(c->cpu),c->flgDOS,c->flgBDI,c->p7FFD);fflush(stdout);
 active=1;
 if(fdd_fault&&(!strcmp(fdd_fault,"CRC_FIRST")||!strcmp(fdd_fault,"CRC_TRACK1"))){
   Floppy *fl=c->dif->fdc->flop[0];int tr=!strcmp(fdd_fault,"CRC_TRACK1");
   int pos=fl->data[tr].map[1];assert(pos>0&&pos<fl->trklen);
   fl->data[tr].byte[pos]^=1;printf("RAW CRC FAULT track=%d byte=%d\n",tr,pos);
 }
 if(fdd_fault&&!strcmp(fdd_fault,"REAL_SHORT"))assert(flp_format_trk(c->dif->fdc->flop[0],0,16,128,(char*)zero_track));
 if(fdd_fault&&!strcmp(fdd_fault,"REAL_LONG"))assert(flp_format_trk(c->dif->fdc->flop[0],0,8,512,(char*)zero_track));
 if(fdd_fault&&!strcmp(fdd_fault,"NO_SECTOR"))assert(flp_format_trk(c->dif->fdc->flop[0],0,8,256,(char*)zero_track));
 for(int j=0;j<65536;j++)baseline_ram[j]=memRd(c->mem,j);
 if(!strcmp(argv[5],"-")){
  for(int t=0;t<3;t++){for(int j=0;j<4096;j++)memWr(c->mem,0xa000+j,0xcc);api(c,0,0,0,0,1);api(c,0,t,0,16,5);int diff=0;for(int j=0;j<4096;j++)diff+=memRd(c->mem,0xa000+j)!=expected[t*4096+j];printf("FDD TRACK=%d diff=%d\n",t,diff);assert(!diff);}
 }else{
  FILE*f=fopen(argv[5],"rb");assert(f);int i=0,b;while((b=fgetc(f))!=EOF){assert(i<4096);memWr(c->mem,0x8000+i++,b);}fclose(f);
  /* Inputs are slot numbers, never arbitrary LBA. 0x9000 is standalone status. */
  for(int j=0;j<32;j++)memWr(c->mem,0x9000+j,0);memWr(c->mem,0x9002,atoi(argv[6]));memWr(c->mem,0x9003,atoi(argv[7]));
  memWr(c->mem,0x9004,fdd_authorized?0x59:0);
  c->cpu->flgHALT=0;cpu_set_pc(c->cpu,0x8000);
  long long n=0,limit=1500000000LL,bios_start=0;const char *limit_env=getenv("FDD_LIMIT");
 long long bios_limit=limit_env?atoll(limit_env):30000000LL;
 while(n<limit){
  int pc=cpu_get_pc(c->cpu);
  if(driver_active&&pc>=0x8000){
   driver_active=0;write_driver=0;if(n-driver_start>max_driver_steps)max_driver_steps=n-driver_start;
  }
  if(!driver_active&&(pc==0x3d88||pc==0x3d8b)){driver_active=1;write_driver=pc==0x3d8b;driver_start=n;fdd_calls++;}
  if(driver_active&&n-driver_start>40000000LL){fprintf(stderr,"DRIVER HOST WATCHDOG PC=%04x\n",pc);return 98;}

  if(bios_active&&pc==bios_return)bios_active=0;
  if(!bios_active&&pc==0x3d13){int sp=cpu_get_sp(c->cpu);bios_return=memRd(c->mem,sp)|(memRd(c->mem,sp+1)<<8);bios_active=1;bios_start=n;bios_calls++;}
  if(bios_active&&n-bios_start>=bios_limit){bios_aborted=1;printf("HOST BIOS WATCHDOG call=%d PC=%04x return=%04x\n",bios_calls,pc,bios_return);break;}
  if(c->cpu->flgHALT&&!bios_active)break;compExec(c);n++;
 }
  printf("ENDED steps=%lld status=%02x progress=%d PC=%04x DOS=%d P7=%02x SP=%04x\n",n,memRd(c->mem,0x9000),memRd(c->mem,0x9001),cpu_get_pc(c->cpu),c->flgDOS,c->p7FFD,cpu_get_sp(c->cpu));
  printf("VERIFIED_SECTORS=%u RANGE=%u..%u BIOS_CALLS=%d HOST_WATCHDOG=%d BIOS_NON_SCREEN_WRITES=%llu\n",
  memRd(c->mem,0x9006)|(memRd(c->mem,0x9007)<<8),
  (unsigned)memRd(c->mem,0x9008)|((unsigned)memRd(c->mem,0x9009)<<8)|((unsigned)memRd(c->mem,0x900a)<<16)|((unsigned)memRd(c->mem,0x900b)<<24),
  (unsigned)memRd(c->mem,0x900c)|((unsigned)memRd(c->mem,0x900d)<<8)|((unsigned)memRd(c->mem,0x900e)<<16)|((unsigned)memRd(c->mem,0x900f)<<24),bios_calls,bios_aborted,bios_non_screen);
 printf("DIRECT_CALLS=%d MAX_CALL_STEPS=%d DRQ_POLLS=%d DATA_BYTES=%d FORCE=%d FDD_REASON=%02x\n",fdd_calls,max_driver_steps,fd_port_in,fd_data_in,force_cmd,memRd(c->mem,0x9010));
 printf("DIRECT_RAM_RANGES");for(int j=0;j<65536;){if(!driver_writes[j]){j++;continue;}int start=j;while(j<65536&&driver_writes[j])j++;printf(" %04x-%04x",start,j-1);}puts("");
 int sysdiff=0;for(int j=0x5b00;j<0x8000;j++)sysdiff+=baseline_ram[j]!=memRd(c->mem,j);printf("SYSTEM_RAM_DIFF=%d\n",sysdiff);
 printf("BIOS_WRITE_RANGES");for(int j=0;j<65536;){if(!bios_writes[j]){j++;continue;}int start=j;while(j<65536&&bios_writes[j])j++;printf(" %04x-%04x",start,j-1);}puts("");
 if(n>=limit)return 94;
 }
 printf("ATA READ=%d IDENTIFY=%d WRITE=%d FDC commands=%d read=%d write=%d\n",cmd_read,cmd_ident,cmd_write,fdc_cmd,fdc_read,fdc_write);
 printf("FDD_DATA_OUT_PORT_WRITES=%d\n",fd_data_out);
 if(fdd_authorized&&strcmp(argv[4],"none")&&fdc_write){
   assert(saveTRD(c,argv[4],0)==ERR_OK);printf("SAVED CLONED TRD\n");
 }
 ideCloseFiles(c->ide);return 0;
}
