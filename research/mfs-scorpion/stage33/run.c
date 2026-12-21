#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <assert.h>
#include "spectrum.h"
#include "cpu/Z80/z80.h"
#include "filetypes/filetypes.h"
#include "../stage22/croc_model.h"
#include "../stage28/capture.h"
#include "nav.h"
#include "parent.h"
static int modal,opened,closed,after;
static unsigned ata_id,ata_read,modal_in,modal_writes;
static unsigned lbas[64];
static unsigned char ram2_before[16384], screen_before[6912];
static unsigned original_sp;
static void load(const char*path,void*b,size_t n){
 FILE*f=fopen(path,"rb");assert(f&&fread(b,1,n,f)==n&&fgetc(f)==EOF);fclose(f);
}
static size_t file_into(Computer*c,int start,const char*p,int cap){
 FILE*f=fopen(p,"rb");assert(f);int k=0,v;while((v=fgetc(f))!=EOF){assert(k<cap);memWr(c->mem,start+k++,v);}
 fclose(f);assert(k>0);return k;
}
static void word(Computer*c,int a,unsigned v){memWr(c->mem,a,v&255);memWr(c->mem,a+1,(v>>8)&255);}
static int within(int a,int base,int n){return a>=base&&a<base+n;}
static int win(int k){
 unsigned x=k%32;
 return x>=8&&x<24&&((k>=0x800&&k<0x1000&&(k%256)<192)||(k>=0x1900&&k<0x19c0));
}
static void ww(Computer*c,int a,int v){
 xAdr p=mem_get_xadr(c->mem,a);
 assert(p.type==MEM_RAM);
 if(modal){
  unsigned bank=p.abs/16384;
  if(bank==5){if(!within(a,0x4000,6912)||!win(a-0x4000)){fprintf(stderr,"bad window %04x\n",a);exit(95);}modal_writes++;}
  else assert(bank==6&&(within(a,0xe800,0x60)||within(a,0xe880,0x80)||within(a,0xff00,256)||within(a,0xd000,864)||within(a,0xd4f0,6)));
 }
 stdMWr(c,a,v);
}
static void po(Computer*c,int p,int v){
 assert(!modal);
 if(p==0x7ffd){assert(v==0x16);croc_out(c,p,v);return;}
 assert(p==0x80d0||p==0x8050||p==0x8070||p==0x8090||p==0x80b0||p==0x80f0);
 if(p==0x80f0){
  assert(v==0x20||v==0xec);
  ATADev*d=c->ide->master;
  if(v==0x20){assert(ata_read<64 && (d->reg.head&HDF_LBA) && !(d->reg.head&HDF_DRV) && d->reg.count==1);
   lbas[ata_read++]=(unsigned)d->reg.sec+((unsigned)d->reg.cyl<<8)+((unsigned)(d->reg.head&15)<<24);
  }else ata_id++;
 }
 croc_out(c,p,v);
}
static int pi(Computer*c,int p){
 if(modal){if(p!=0xfefe&&p!=0x7ffe&&p!=0xeffe&&p!=0xbffe){fprintf(stderr,"port %04x at PC=%04x SP=%04x after=%d\n",p,cpu_get_pc(c->cpu),cpu_get_sp(c->cpu),after);exit(99);}modal_in++;}
 else assert((p&255)==0xfe||p==0x80f0||p==0x8010||p==0x8011);
 return croc_in(c,p);
}
static void do_step(Computer*c){
 int pc=cpu_get_pc(c->cpu);
 if(pc==0xd400){
  assert(!modal&&opened==closed&&c->p7FFD==0x16);
  memcpy(screen_before,c->mem->ramData+5*16384,6912);
  memcpy(ram2_before,c->mem->ramData+2*16384,16384);
  original_sp=cpu_get_sp(c->cpu);assert(original_sp==0xaffe);
  modal=1;opened++;after=0;
 }
 if(pc==NAV_CLOSED){assert(modal&&!after);after=1;}
 if(after&&modal&&(pc==P_KEYWAIT||pc==P_ROOT_RELOAD)){
  assert(cpu_get_sp(c->cpu)==0xb000&&c->p7FFD==0x16);
  assert(!memcmp(screen_before,c->mem->ramData+5*16384,6912));
  assert(!memcmp(ram2_before,c->mem->ramData+2*16384,16384));
  closed++;modal=0;
  printf("RETURN %d PC=%04x SP=%04x parent_ram_diff=0 screen_diff=0 page=%u level=%u\n",closed,pc,cpu_get_sp(c->cpu),memRd(c->mem,P_PAGE),memRd(c->mem,P_LEVEL));
 }
 compExec(c);
}
static void until(Computer*c,int goal){
 for(int i=0;i<2000000;i++){
  if(cpu_get_pc(c->cpu)==goal)return;
  do_step(c);
 }
 fprintf(stderr,"TIMEOUT goal=%04x PC=%04x status=%02x SP=%04x\n",goal,cpu_get_pc(c->cpu),memRd(c->mem,0x8c00),cpu_get_sp(c->cpu));exit(97);
}
static void key(Computer*c,int r,int b){comp_kbd_release(c);c->keyb->map[r]&=~(1<<b);}
static void tap(Computer*c,int r,int b,int shift,int goal){
 key(c,r,b);if(shift)c->keyb->map[7]&=~1;
 // Leave the previous observation point before using it as a new target.
 do_step(c);until(c,goal);comp_kbd_release(c);
}
int main(int argc,char**argv){
 assert(argc==10);
 Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);
 load(argv[1],c->mem->romData,524288);
 HardWare hw=*c->hw;hw.mapMem=croc_map;hw.out=po;hw.in=pi;hw.mwr=ww;c->hw=&hw;
 c->reg[510]=0;c->reg[511]=0;
 vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);
 compReset(c,RES_SHADOW);croc_page(c,0x7ffd,0x16);
 ide_set_type(c->ide,IDE_NEMO);c->ide->master->type=IDE_ATA;c->ide->master->hasLBA=1;
 ideSetImage(c->ide,IDE_MASTER,argv[2]);assert(c->ide->master->file);
 fclose(c->ide->master->file);c->ide->master->file=fopen(argv[2],"rb");assert(c->ide->master->file);
 assert(file_into(c,0x8c20,"parent.bin",P_LEN)==P_LEN);
 file_into(c,0xd400,"modal.bin",112);
 file_into(c,0xcd00,"nav.bin",NAV_LEN);
 file_into(c,0xcb60,"../stage31/transition.bin",320);
 file_into(c,0xc700,argv[3],258);
 file_into(c,0xca00,argv[4],336);
 assert(memRd(c->mem,0xca07)==0xcd&&memRd(c->mem,0xca08)==0x3d&&memRd(c->mem,0xca09)==0xca);
 word(c,0xca08,0xd450);
 file_into(c,0xc850,argv[5],16);
 file_into(c,0xe000,argv[6],2048);
 file_into(c,0xc900,argv[7],189);
 file_into(c,0x4800,"../stage24/scanner.bin",1540);
 file_into(c,0x5400,"../stage24/common.bin",476);
 FrameCapture fr;load(argv[8],&fr,sizeof fr);
 for(int i=0;i<16;i++)memWr(c->mem,0xd500+i,fr.ix_before[i]);
 for(int i=0;i<64;i++)memWr(c->mem,0xd510+i,fr.iy_before[i]);
 word(c,0xea03,0xe000);word(c,0xe8a0,0xe8b0);word(c,0xe8b0,0xca95);word(c,0xe8a2,0);word(c,0xe8a4,3);
 memWr(c->mem,0xe8a6,0);memWr(c->mem,0xe8a7,2);memWr(c->mem,0xe8a8,0x9a);memWr(c->mem,0xe8a9,0);memWr(c->mem,0xe8aa,fr.iy_before[47]);word(c,0xe8ac,0xe800);
 int pattern=strcmp(argv[9],"pattern")==0;assert(pattern||strcmp(argv[9],"plain")==0);
 unsigned char start[]={0xf3,0x31,0xe0,0xff,0xcd,0x08,0x48,0xc3,0x20,0x8c};
 for(int i=0;i<sizeof start;i++)memWr(c->mem,0xd600+i,start[i]);
 c->cpu->flgIFF1=c->cpu->flgIFF2=c->cpu->flgHALT=0;cpu_set_pc(c->cpu,0xd600);
 comp_kbd_release(c);until(c,0xd607);
 // Scanner's disposable screen overlay must finish before seeding the background.
 if(pattern)for(int i=0x800;i<0x1000;i++)if(win(i))memWr(c->mem,0x4000+i,1+i%255);
 until(c,P_KEY_POLL);
 assert(memRd(c->mem,0x5600)==0xa5&&memRd(c->mem,0x8c00)==0xa5&&memRd(c->mem,P_LEVEL)==0&&memRd(c->mem,P_PAGE)==0&&ata_read>0);
 printf("PARENT scan=%02x browser=%02x initial_reads=%u\n",memRd(c->mem,0x5600),memRd(c->mem,0x8c00),ata_read);
 unsigned initial=ata_read;
 for(int k=0;k<2;k++){
  tap(c,0,2,0,NAV_POLL);assert(modal&&memRd(c->mem,0xe800)==0);
  tap(c,3,4,1,NAV_WAIT_RELEASE);assert(memRd(c->mem,0xe800)==1);
  until(c,NAV_POLL);
  tap(c,0,0,1,P_KEYWAIT);
  do_step(c);until(c,P_KEY_POLL);
  assert(!modal&&closed==k+1&&ata_read==initial);
  if(k==0){
   tap(c,0,3,0,P_KEYWAIT);do_step(c);until(c,P_KEY_POLL);
   assert(memRd(c->mem,P_PAGE)==1);puts("PARENT page advanced after cancel");
  }
 }
 tap(c,0,3,0,P_KEYWAIT);do_step(c);until(c,P_KEY_POLL);assert(memRd(c->mem,P_PAGE)==2);
 tap(c,0,2,0,NAV_POLL);assert(modal&&memRd(c->mem,0xe800)==0);
 tap(c,3,4,1,NAV_WAIT_RELEASE);assert(memRd(c->mem,0xe800)==1);
 until(c,NAV_POLL);
 tap(c,1,0,0,NAV_WAIT_RELEASE);assert(modal&&memRd(c->mem,0xe800)==1&&ata_read==initial);
 puts("GUARD Enter on Delete ignored, no ATA command");
 until(c,NAV_POLL);
 tap(c,3,3,1,NAV_WAIT_RELEASE);assert(memRd(c->mem,0xe800)==0);
 until(c,NAV_POLL);
 tap(c,1,0,0,P_ROOT_RELOAD);
 do_step(c);until(c,P_KEY_POLL);
 assert(!modal&&closed==3&&memRd(c->mem,P_PAGE)==0&&memRd(c->mem,P_LEVEL)==0&&memRd(c->mem,0x8c00)==0xa5&&ata_read==initial+3);
 assert(lbas[initial]==0&&lbas[initial+1]==32&&lbas[initial+2]==33);
 printf("LOCAL_PARTITIONS read_lba=%u,%u,%u\n",lbas[initial],lbas[initial+1],lbas[initial+2]);
 printf("PARENT_PASS modals=%d page=0 local_partitions_reads=%u identify=%u modal_key_reads=%u modal_screen_writes=%u ATA_WRITES=0\n",closed,ata_read-initial,ata_id,modal_in,modal_writes);
 fclose(c->ide->master->file);c->ide->master->file=NULL;
 return 0;
}
