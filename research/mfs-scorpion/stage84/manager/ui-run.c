#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
#include <sys/stat.h>
#include <unistd.h>
#include <limits.h>
#include "spectrum.h"
#include "cpu/Z80/z80.h"
#include "filetypes/filetypes.h"
#include "croc_model.h"
#include "ram-layout.h"
typedef struct {unsigned address,size,offset,stored,packed;} Chunk;
#include "image-layout.h"
#include "unpack-chunk.h"
#define P_KEY_POLL 0x8e01
#define P_CREATE_PROMPT 0xa806
#define P_CREATE_TYPE 0xa813
#define P_CREATE_CONFIRM 0xa92c
#define P_UI_RESULT 0xaa4f
#define P_CREATE_FOUND 0xaa05
static unsigned char trd[655360],preserved[1048576],stock_rom[524288],screen0[6912],bank2[16384];
static unsigned booted,scanner,ready,native_return,fdc_cmds,fdc_reads,ata_read,ata_identify,modal,after,returned;
static unsigned last_lba[20000],pc_prev;
static unsigned watch_writes[64], ata_write, data_out, allow_write, zero_mode, manage_mode;
static int manage_cross,manage_second,manage_last,manage_stale_delete;
static int test_cross_insert,test_cross_delete,test_cross_h,test_active,test_format,test_repair,zero_flush;
static unsigned flush_issued,flush_done,flush_busy;
static int flush_active;
static const unsigned h_order[]={1024,1025,33,32};
static int reached_list,reached_confirm,reached_error,gap_mode,copy_mode,copy_import,copy_export,copy_active,fdc_write,fdc_at_start;
static unsigned slot;
static int rom2(Computer*c,int a){xAdr p=mem_get_xadr(c->mem,a);return p.type==MEM_ROM&&p.abs/16384==slot*4+2;}
static void get(const char*p,void*b,size_t n){FILE*f=fopen(p,"rb");assert(f&&fread(b,1,n,f)==n&&fgetc(f)==EOF);fclose(f);}
/* Native ROM must not touch the obsolete bank6 RLE loader or its old gap. */
static int legacy_watch;
static unsigned char legacy_before[256];
static int legacy_addr(Computer*c,int a){
 if(!legacy_watch||native_return||a<0xc600||a>=0xc700)return 0;
 xAdr p=mem_get_xadr(c->mem,a);return p.type==MEM_RAM&&p.abs/16384==6;
}
static int mread(Computer*c,int a,int m){
 if(legacy_addr(c,a)){fprintf(stderr,"Unexpected legacy codec bank6 read %04x PC=%04x\n",a,cpu_get_pc(c->cpu));exit(96);}
 return stdMRd(c,a,m);
}
static void wr(Computer*c,int a,int v){
 if(legacy_addr(c,a)){fprintf(stderr,"Unexpected legacy codec bank6 write %04x PC=%04x\n",a,cpu_get_pc(c->cpu));exit(96);}
 xAdr p=mem_get_xadr(c->mem,a);
 if(booted&&!native_return&&p.type==MEM_RAM){unsigned b=p.abs/16384;watch_writes[b]++;assert(b==2||b==5||b==6||(copy_active&&b==0&&a>=0xc000&&a<0xe400));}
 stdMWr(c,a,v);
}
static void out(Computer*c,int p,int v){
 if(c->flgBDI&&(p&255)==0x1f){
  fdc_cmds++;if(copy_active&&fdc_reads-fdc_at_start<2)printf("FDC cmd=%02x trk=%d side=%d\n",v,c->dif->fdc->trk,c->dif->fdc->side);
  if((v&0xe0)==0xa0||(v&0xf0)==0xf0){
    FDC*d=c->dif->fdc;
    assert(copy_active&&copy_export&&fdc_write<2560&&v==(d->side?0xaa:0xa2)&&d->flp==d->flop[0]&&!d->flp->protect&&d->trk*2+d->side==fdc_write/16&&d->sec==fdc_write%16+1);
    fdc_write++;
  }
  if((v&0xe0)==0x80)fdc_reads++;
 }
 if(p==0x8010||p==0x8011){assert(allow_write&&ata_write>=1&&data_out<ata_write*512);data_out++;}
 if(p==0x80f0&&v==0xe7){
  assert(booted&&allow_write&&(test_cross_insert||test_cross_delete||test_cross_h||test_active||test_format||test_repair||zero_flush)&&ata_write==flush_issued+1&&flush_done==flush_issued);
  if(zero_flush){unsigned plan[]={0,1024,1025,33,32,32};assert(ata_write>=1&&ata_write<=6&&ata_read&&last_lba[ata_read-1]==plan[ata_write-1]);}
  else assert(ata_read&&last_lba[ata_read-1]==(test_repair?0:test_format?(ata_write==1?2308:2307):test_active?(ata_write==1?32:0):test_cross_h?h_order[ata_write-1]:(unsigned)(test_cross_insert?34-ata_write:31+ata_write)));
  assert((zero_flush||memRd(c->mem,0x4701)==ata_write)&&data_out==ata_write*512);
  flush_issued++;flush_busy=9;flush_active=1;
  printf("FLUSH CMD %u\n",flush_issued);return;
 }
 if((p&255)==0xf0){
  flush_active=0;
  if(v==0x30&&p==0x80f0){
   ATADev*d=c->ide->master;
   unsigned plan[]={0,1024,1025,33,32,32};
   unsigned lba=d->reg.sec+((unsigned)d->reg.cyl<<8)+((unsigned)(d->reg.head&15)<<24);
   assert(booted&&allow_write&&(d->reg.head&HDF_LBA)&&!(d->reg.head&HDF_DRV)&&d->reg.count==1&&data_out==ata_write*512);
   if(zero_mode)assert(ata_write<6&&lba==plan[ata_write]);
   else if(test_format)assert(ata_write<2&&lba==(ata_write==0?2308:2307)&&flush_done==ata_write);
   else if(test_repair)assert(ata_write==0&&lba==0&&flush_done==0);
   else if(test_active)assert(ata_write<2&&lba==(ata_write==0?32:0)&&flush_done==ata_write);
   else if(test_cross_h)assert(ata_write<4&&lba==h_order[ata_write]&&flush_done==ata_write);
   else if(test_cross_insert||test_cross_delete)assert(ata_write<2&&lba==(test_cross_insert?33-ata_write:32+ata_write)&&flush_done==ata_write);
   else assert(ata_write==0&&lba==32);
   printf("WRITE LBA=%u\n",lba);
   ata_write++;
  }else if(!((!booted||p==0x80f0)&&(v==0x20||v==0xec||(!booted&&(v==0x91||(v&0xf0)==0x10))))){fprintf(stderr,"ATA OUT %04x %02x PC=%04x booted=%u\n",p,v,cpu_get_pc(c->cpu),booted);exit(99);}
  if(v==0x20&&booted){
   ATADev*d=c->ide->master;
   assert(ata_read<20000&&(d->reg.head&HDF_LBA)&&!(d->reg.head&HDF_DRV)&&d->reg.count==1);
   last_lba[ata_read++]=(unsigned)d->reg.sec+((unsigned)d->reg.cyl<<8)+((unsigned)(d->reg.head&15)<<24);
  }else if(v==0xec&&booted)ata_identify++;
 }
 if(booted&&!native_return&&p==0x7ffd){assert(v==0x16||v==7||(copy_mode&&(v==6||v==0x10)));printf("PAGE %02x PC=%04x\n",v,cpu_get_pc(c->cpu));}
 croc_out(c,p,v);
 if(p==0x80f0&&v==0xec&&booted)c->ide->master->buf.data[167]=(test_cross_insert||test_cross_delete||test_cross_h||test_active||test_format||test_repair||zero_flush)?0x50:0;
}
static int in(Computer*c,int p){
 if(flush_active&&p==0x80f0){
  if(flush_busy){flush_busy--;return 0x80;}
  if(flush_done<flush_issued){
   FILE*f=c->ide->master->file;assert(f&&!fflush(f)&&!fsync(fileno(f)));
   flush_done++;printf("FLUSH OK %u\n",flush_done);
  }
  return 0x50;
 }
 int v=croc_in(c,p);if(copy_active&&c->flgBDI&&(p&255)==0x1f&&fdc_reads-fdc_at_start<2)printf("FDC status=%02x\n",v);return v;}
static void step(Computer*c){
 int pc=cpu_get_pc(c->cpu);if(pc==P_LIST_WAIT)reached_list=1;if(pc==P_CREATE_CONFIRM)reached_confirm=1;if(pc==0xa94c)reached_error=1;

 if(!booted&&pc==0xd600&&c->p7FFD==0x16){
  for(unsigned i=0;i<sizeof chunks/sizeof *chunks;i++){
   const Chunk*b=&chunks[i];
   if(b->address==0xc600){assert(b->size==45);continue;}
   unsigned char expected[16384];
   assert(b->size<=sizeof expected);
   unpack_chunk(b,trd+4096+b->offset,expected);
   for(unsigned j=0;j<b->size;j++)if(memRd(c->mem,b->address+j)!=expected[j]){
    fprintf(stderr,"BOOT COPY mismatch address=%04x\n",b->address+j);exit(95);
   }
  }
  assert(!memcmp(c->mem->ramData+6*16384+0x600,legacy_before,sizeof legacy_before));
  assert(!fdc_reads);
  booted=1;scanner=1;
  printf("BOOT ROM sectors_read_commands=%u copied_segments=%zu bytes=%u legacy_bank6_unchanged=256 PC=%04x P7=%02x\n",fdc_reads,sizeof chunks/sizeof *chunks-1,Z80_PAYLOAD_BYTES-45,pc,c->p7FFD);
 }
 if(booted&&pc==0&&rom2(c,pc)){native_return=1;puts("RETURN entered original ROM2 reset entry at #0000");}
 if(pc==P_CREATE_FOUND)printf("KEY %02x BC=%04x HL=%04x\n",memRd(c->mem,cpu_get_reg(c->cpu,"HL",NULL)),cpu_get_reg(c->cpu,"BC",NULL),cpu_get_reg(c->cpu,"HL",NULL));pc_prev=pc;compExec(c);
}
static void tick(Computer*c,unsigned n){while(n--)step(c);}
static void shot(Computer*c,const char*path);
static void until(Computer*c,int addr,unsigned limit){
 for(unsigned n=0;n<limit;n++){
  if(cpu_get_pc(c->cpu)==addr)return;step(c);
 }
 shot(c,"timeout.scr");
 fprintf(stderr,"TIMEOUT expected=%04x PC=%04x prev=%04x SP=%04x P7=%02x DOS=%d ROM=%d reads=%u booted=%u\n",addr,cpu_get_pc(c->cpu),pc_prev,cpu_get_sp(c->cpu),c->p7FFD,c->flgDOS,c->flgROM,fdc_reads,booted);
 fprintf(stderr,"STATUS ui=%02x creator=%02x browser=%02x init=%02x root=%02x\n",memRd(c->mem,P_UI_RESULT),memRd(c->mem,0x4700),memRd(c->mem,0x8c00),memRd(c->mem,0x9993),memRd(c->mem,0x920b));
 exit(97);
}
static void key(Computer*c,int r,int bit,int shift){
 comp_kbd_release(c);c->keyb->map[r]&=~(1<<bit);if(shift)c->keyb->map[7]&=~1;
}
static void keyline(Computer*c,int r,int bit,int symbol){
 key(c,r,bit,0);if(symbol)c->keyb->map[0]&=~2;
 tick(c,30000);comp_kbd_release(c);tick(c,90000);
}
static void tap(Computer*c,int r,int bit,int shift,int addr){
 key(c,r,bit,shift);step(c);until(c,addr,2000000);comp_kbd_release(c);
}
static void shot(Computer*c,const char*path){
 FILE*f=fopen(path,"wb");assert(f);
 assert(fwrite(c->mem->ramData+5*16384,1,6912,f)==6912);
 fclose(f);
}
int main(int argc,char**argv){
 assert(argc==6||argc==7);test_format=!strncmp(argv[5],"format-",7);test_repair=!strncmp(argv[5],"menu-3-repair-",14);test_active=!strncmp(argv[5],"active-",7);test_cross_h=!strcmp(argv[5],"H-cross");test_cross_insert=!strcmp(argv[5],"gap-cross");test_cross_delete=!strcmp(argv[5],"menu-1-delete-cross"); copy_mode=!strncmp(argv[5],"copy-",5);copy_import=!strcmp(argv[5],"copy-import");copy_export=!strcmp(argv[5],"copy-export")||!strcmp(argv[5],"copy-protected")||!strcmp(argv[5],"copy-bootdisk");assert((argc==7)==copy_mode);
 get(argv[2],stock_rom,524288);get(argv[3],trd,sizeof trd);
 Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);
 memcpy(c->mem->romData,stock_rom,sizeof stock_rom);
 HardWare hw=*c->hw;hw.mapMem=croc_map;hw.out=out;hw.in=in;hw.mwr=wr;hw.mrd=mread;c->hw=&hw;
 slot=getenv("MFS_ROM_SLOT")?atoi(getenv("MFS_ROM_SLOT")):0;assert(slot<8);c->reg[510]=slot;c->reg[511]=0;
 vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);
 difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);c->ide->master->type=IDE_ATA;c->ide->master->hasLBA=1;
 if(strcmp(argv[4],"none")){
  ideSetImage(c->ide,IDE_MASTER,argv[4]);assert(c->ide->master->file);fclose(c->ide->master->file);
  manage_mode=!strncmp(argv[5],"manage-",7);
  manage_cross=!strcmp(argv[5],"manage-cross");manage_second=!strcmp(argv[5],"manage-second");manage_last=!strcmp(argv[5],"manage-last63");manage_stale_delete=!strcmp(argv[5],"manage-stale-delete");
  int writable=1; zero_mode=!strcmp(argv[5],"create-zero");zero_flush=zero_mode&&getenv("MFS_ZERO_FLUSH");
  if(writable){
   struct stat st; char p[PATH_MAX],cwd[PATH_MAX];
   assert(getenv("LAB38_WRITE")&&!strcmp(getenv("LAB38_WRITE"),"YES"));
   assert(!lstat(argv[4],&st)&&S_ISREG(st.st_mode)&&st.st_nlink==1&&realpath(argv[4],p)&&getcwd(cwd,sizeof cwd)&&!strncmp(p,cwd,strlen(cwd))&&p[strlen(cwd)]=='/');
  }
  c->ide->master->file=fopen(argv[4],writable?"r+b":"rb");assert(c->ide->master->file);
 }
 compReset(c,RES_SHADOW);
 /* Oracle TRD is never mounted at boot. */
 comp_kbd_release(c);
 tick(c,2000000);
 assert(c->p7FFD==7&&rom2(c,cpu_get_pc(c->cpu))&&cpu_get_pc(c->cpu)>=0x3680&&cpu_get_pc(c->cpu)<0x3688);
 printf("RESET stock_menu PC=%04x P7=%02x\n",cpu_get_pc(c->cpu),c->p7FFD);
 shot(c,"reset.scr");
 // Disk data canaries only: the test never writes machine code to RAM.
 // The D filesystem metadata and directory are not touched.
 for(unsigned i=0;i<256;i++){
  c->mem->ramData[8*16384+0x100+i]=(i*73+0x81)&255;
  c->mem->ramData[63*16384+0x3000+i]=(i*41+0x39)&255;
 }
 memcpy(preserved,c->mem->ramData,sizeof preserved);
 // Select HDD MFS (index 2) by physical keyboard on the native menu.
 for(int i=0;i<2;i++){key(c,3,4,1);tick(c,100000);comp_kbd_release(c);tick(c,2000000);}
 if(!getenv("VERIFY_BANK6_GAPS"))for(unsigned i=0;i<256;i++)c->mem->ramData[6*16384+0x600+i]=((i*73+81)%255)+1;
 memcpy(legacy_before,c->mem->ramData+6*16384+0x600,sizeof legacy_before);
 legacy_watch=1;
 key(c,1,0,0);tick(c,100000);comp_kbd_release(c);
 if(!strncmp(argv[5],"error-",6)||zero_mode){
  until(c,0x913f,16000000);assert(booted&&!ata_write);
  unsigned status=memRd(c->mem,0x8c00);
  if(zero_mode){
   assert(status==0xe8&&memRd(c->mem,0x920a)==1);
   tap(c,2,2,0,0x9800);until(c,0x9814,2000000);
   tap(c,2,4,0,0x9827);allow_write=1;until(c,P_KEY_POLL,3000000);
   assert(ata_write==1&&data_out==512&&memRd(c->mem,0x9993)==0xa5);
   allow_write=0;
   assert(memRd(c->mem,0x920b)==1);
   key(c,2,0,0);tick(c,100000);comp_kbd_release(c);until(c,P_KEY_POLL,2000000);
   key(c,3,4,1);tick(c,100000);comp_kbd_release(c);until(c,P_KEY_POLL,2000000);
   key(c,1,0,0);tick(c,100000);comp_kbd_release(c);until(c,P_KEY_POLL,2000000);

   reached_confirm=0;tap(c,7,3,0,P_CREATE_PROMPT);until(c,P_CREATE_TYPE,2000000);tick(c,1000);
   keyline(c,5,4,0);keyline(c,4,0,0);
   keyline(c,5,4,0);keyline(c,5,3,0);keyline(c,6,2,0);keyline(c,1,0,0);
   if(!reached_confirm)until(c,P_CREATE_CONFIRM,20000000);tick(c,1000);
   assert(memRd(c->mem,P_UI_RESULT)==0xa6&&ata_write==1);
   allow_write=1;keyline(c,2,4,0);until(c,P_KEY_POLL,20000000);
   assert(memRd(c->mem,P_UI_RESULT)==0xa5&&ata_write==5&&data_out==2560&&!memRd(c->mem,0x920b));
   reached_confirm=0;tap(c,7,3,0,P_CREATE_PROMPT);until(c,P_CREATE_TYPE,2000000);tick(c,1000);
   keyline(c,2,2,0);keyline(c,4,0,0);
   keyline(c,2,2,0);keyline(c,6,1,0);keyline(c,6,2,0);keyline(c,2,1,0);keyline(c,6,1,0);keyline(c,1,0,0);
   if(!reached_confirm)until(c,P_CREATE_CONFIRM,20000000);tick(c,1000);
   assert(memRd(c->mem,P_UI_RESULT)==0xa6&&ata_write==5);
   keyline(c,2,4,0);until(c,P_KEY_POLL,20000000);
   assert(memRd(c->mem,P_UI_RESULT)==0xa5&&ata_write==6&&data_out==3072&&flush_done==(zero_flush?6:0));
   allow_write=0;shot(c,"created.scr");
  }else{
   assert(status==(!strcmp(argv[5],"error-no-hdd")?0xe1:!strcmp(argv[5],"error-no-mfs")?0xe7:!strcmp(argv[5],"error-zero")?0xe8:0xe2));
   printf("ERROR status=%02x\n",status);shot(c,"error.scr");
  }
 }else{
 until(c,P_KEY_POLL,16000000);step(c);
 assert(booted&&memRd(c->mem,0x8c00)==0xa5);shot(c,"utility.scr");
 // Physical P -> global partition table -> down on MFS -> Enter local.
 key(c,2,0,0);tick(c,100000);comp_kbd_release(c);until(c,P_KEY_POLL,2000000);
 shot(c,"global.scr");
 assert(memRd(c->mem,0x8000)==0xff&&memRd(c->mem,0x8005)==0xfd);
 key(c,3,4,1);tick(c,100000);comp_kbd_release(c);until(c,P_KEY_POLL,2000000);
 key(c,1,0,0);tick(c,100000);comp_kbd_release(c);until(c,P_KEY_POLL,2000000);
 shot(c,"browser.scr");
 if(!strcmp(argv[5],"window-navigation")){
  // .., PAD, games, iS-DOS, trailing real free extent.
  assert(memRd(c->mem,0x8000)==0xff&&memRd(c->mem,0x8005)==0&&memRd(c->mem,0x800a)==1);
  assert(memRd(c->mem,0x800f)==2&&memRd(c->mem,0x8014)==0xfe);
  unsigned gap=0;for(int j=0;j<4;j++)gap|=(unsigned)memRd(c->mem,0x8015+j)<<(8*j);
  assert(gap==499744-2819);
  for(int j=0;j<2;j++){key(c,3,4,1);tick(c,100000);comp_kbd_release(c);until(c,P_KEY_POLL,2000000);}
  shot(c,"selected.scr");
  assert(memRd(c->mem,0x5904)==0x29);
  key(c,1,0,0);tick(c,100000);comp_kbd_release(c);
  until(c,P_KEY_POLL,4000000);assert(memRd(c->mem,0x8fe8)==1);
  shot(c,"disks.scr");
  // Enter on .. returns to local without any copy.
  key(c,1,0,0);tick(c,100000);comp_kbd_release(c);
  until(c,P_KEY_POLL,4000000);assert(memRd(c->mem,0x8fe8)==0);
  shot(c,"back.scr");
  key(c,1,0,0);tick(c,100000);comp_kbd_release(c);until(c,P_KEY_POLL,2000000);
  assert(memRd(c->mem,0x8005)==0xfd);
  key(c,1,0,0);tick(c,100000);comp_kbd_release(c);until(c,P_KEY_POLL,2000000);
  shot(c,"back-utility.scr");
  assert(!ata_write);
 }else if(!strcmp(argv[5],"window-scroll")){
  // Cursor crosses 14 visible rows, then goes back one row.
  for(int j=0;j<18;j++){key(c,3,4,1);tick(c,100000);comp_kbd_release(c);until(c,P_KEY_POLL,2000000);}
  shot(c,"scroll.scr");
  assert(memRd(c->mem,0x5a64)==0x29); // last visible row y19, column 4.
  key(c,3,3,1);tick(c,100000);comp_kbd_release(c);until(c,P_KEY_POLL,2000000);
  shot(c,"scroll-up.scr");
  assert(memRd(c->mem,0x5a44)==0x29);
  assert(!ata_write);
 }else if(!strcmp(argv[5],"window-gaps")){
  unsigned char tags[]={0xff,0,0xfe,1,0xfe,2,0xfe};
  for(int j=0;j<7;j++)assert(memRd(c->mem,0x8000+5*j)==tags[j]);
  unsigned expected[]={1283,1181,499744-4512};
  for(int j=0;j<3;j++){
   unsigned n=0;for(int k=0;k<4;k++)n|=(unsigned)memRd(c->mem,0x8000+5*(2+2*j)+1+k)<<(8*k);
   assert(n==expected[j]);
  }
  shot(c,"gaps.scr");assert(!ata_write);
 }else if(!strncmp(argv[5],"context-",8)||!strcmp(argv[5],"active-context")){
  int active=!strcmp(argv[5],"active-context"),trd=!strcmp(argv[5],"context-trd"),cancel=!strcmp(argv[5],"context-cancel");
  int del=!strcmp(argv[5],"context-delete"),commit=!strcmp(argv[5],"context-isdos-confirm"),small=!strcmp(argv[5],"context-small"),edit=!strcmp(argv[5],"context-edit");
  int rows=active||del?3:trd||cancel?2:4;
  for(int j=0;j<rows;j++){key(c,3,4,1);tick(c,100000);comp_kbd_release(c);until(c,P_KEY_POLL,2000000);}
  shot(c,"before-context.scr");
  key(c,1,0,0);tick(c,100000);comp_kbd_release(c);until(c,P_CONTEXT_POLL,2000000);shot(c,"context.scr");
  if(cancel){
   key(c,0,0,1);tick(c,100000);comp_kbd_release(c);until(c,P_KEY_POLL,2000000);
   shot(c,"context-cancel.scr");assert(!ata_write);
  }else{
   if(!trd&&!del&&!small){key(c,3,4,1);tick(c,100000);comp_kbd_release(c);until(c,P_CONTEXT_POLL,2000000);}
   shot(c,"context-selected.scr");
   key(c,1,0,0);tick(c,100000);comp_kbd_release(c);tick(c,100000);
   if(!active&&!del){
    until(c,P_DIALOG_EDIT_POLL,2000000);shot(c,"name.scr");

    if(edit){
     keyline(c,1,0,0); // empty name cannot advance
     assert(memRd(c->mem,0xaa37)==32);
     keyline(c,0,3,0);keyline(c,5,2,0);keyline(c,5,1,0);keyline(c,5,4,0); // newt
     key(c,3,0,1);tick(c,30000);comp_kbd_release(c);tick(c,90000); // CS+0 backspace
     assert(memRd(c->mem,0xaa3a)==32);
    }else {keyline(c,0,3,0);keyline(c,5,2,0);keyline(c,5,1,0);} // new
    shot(c,"name-typed.scr");
    keyline(c,1,0,0);
    until(c,P_DIALOG_EDIT_POLL,2000000);shot(c,"size.scr");
    if(small){
      assert(memRd(c->mem,P_DIALOG_DIALOG_STATE)==3&&memRd(c->mem,P_UI_RESULT)==0xea&&!ata_write);
      shot(c,"error.scr");keyline(c,1,0,0);until(c,P_KEY_POLL,20000000);
      goto context_done;
    }
    unsigned max=memRd(c->mem,P_DIALOG_MAX_SIZE)+256*memRd(c->mem,P_DIALOG_MAX_SIZE+1);
    unsigned min=memRd(c->mem,P_DIALOG_MIN_SIZE)+256*memRd(c->mem,P_DIALOG_MIN_SIZE+1);
    fprintf(stderr,"SIZE min=%u max=%u\n",min,max);
    assert(min==(trd?1:256)&&max==(trd?1:464));
    if(edit){
      keyline(c,4,0,0);keyline(c,1,0,0); // value below min: stay in size
      assert(!ata_write&&memRd(c->mem,P_DIALOG_INPUT_VALUE)==1);
      key(c,3,0,1);tick(c,30000);comp_kbd_release(c);tick(c,90000);
      assert(memRd(c->mem,P_DIALOG_INPUT_VALUE)==0);
    }
    if(trd)keyline(c,4,0,0); else {
     keyline(c,4,2,0);keyline(c,4,2,0);keyline(c,4,2,0); // 333 KiB
    }
    shot(c,"size-typed.scr");keyline(c,1,0,0);
   }
   until(c,P_DIALOG_EDIT_POLL,20000000);
   shot(c,"confirm.scr");
   assert(memRd(c->mem,P_DIALOG_DIALOG_STATE)==2);
   assert(!ata_write&&memRd(c->mem,P_UI_RESULT)==0xa6);
   if(active){
    allow_write=1;keyline(c,2,4,0);until(c,P_KEY_POLL,20000000);
    assert(memRd(c->mem,P_UI_RESULT)==0xa5&&ata_write==2&&flush_done==2);allow_write=0;
    shot(c,"active.scr");
   }else if(del){
    assert(memRd(c->mem,0xaa3d)==2&&memRd(c->mem,0xaa3e)==1);
    keyline(c,5,0,0);until(c,P_KEY_POLL,20000000);assert(!ata_write);
   }else{
    unsigned lo=0,hi=0;for(int j=0;j<4;j++){lo|=(unsigned)memRd(c->mem,0xaa50+j)<<(8*j);hi|=(unsigned)memRd(c->mem,0xaa54+j)<<(8*j);}
    fprintf(stderr,"selected range proposed %u..%u\n",lo,hi);
    assert(lo==(trd?1024:3072)&&hi==(trd?2307:3738));
    if(commit){
     allow_write=1;keyline(c,2,4,0);until(c,P_KEY_POLL,20000000);
     assert(memRd(c->mem,P_UI_RESULT)==0xa5&&ata_write==1);allow_write=0;
     shot(c,"created.scr");
    }else{keyline(c,0,3,0);until(c,P_KEY_POLL,20000000);assert(!ata_write);}
   }
  }
 context_done: ;
 }else if(!strncmp(argv[5],"menu-",5)){
  if(!strcmp(argv[5],"menu-3-overlap")){
   for(int j=0;j<4;j++)assert(memRd(c->mem,0x8000+5*j)==(j?j-1:0xff));
  }
  int row=atoi(argv[5]+5);
  tap(c,0,2,0,0xcd31);shot(c,"modal.scr");
  for(int i=0;i<row;i++){
   tap(c,3,4,1,0xcd0b);step(c);until(c,0xcd31,2000000);
   assert(memRd(c->mem,0xe800)==i+1);
  }
  shot(c,"modal-selected.scr");tap(c,1,0,0,P_MENU_BASE);step(c);
  if(row){
   until(c,0xa9dc,2000000);shot(c,"prompt.scr");if(row==3){fprintf(stderr,"RECALC status=%02x mode=%02x gap=%02x writes=%u PC=%04x\n",memRd(c->mem,P_UI_RESULT),memRd(c->mem,0x4716),memRd(c->mem,0x4705),ata_write,cpu_get_pc(c->cpu));assert(memRd(c->mem,P_UI_RESULT)==(test_repair?0xa7:!strcmp(argv[5],"menu-3-trd-bad")?0xe5:(!strcmp(argv[5],"menu-3-overlap")||!strcmp(argv[5],"menu-3-trd-bounds"))?0xe4:0xa6)&&!ata_write);assert(memRd(c->mem,0xaa3d)==0);}
   tick(c,2000);
   if(test_repair&&!strcmp(argv[5],"menu-3-repair-confirm")){
    allow_write=1;keyline(c,2,4,0);until(c,0xa9f9,20000000);assert(memRd(c->mem,P_UI_RESULT)==0xa5&&ata_write==1&&flush_done==1);allow_write=0;keyline(c,5,0,0);
   }else if(!strcmp(argv[5],"menu-1-delete")||test_cross_delete){
    keyline(c,4,1,0);
    if(!reached_confirm)until(c,P_CREATE_CONFIRM,2000000);
    assert(!ata_write&&memRd(c->mem,P_UI_RESULT)==0xa6);
    allow_write=1;keyline(c,2,4,0);allow_write=0;
   }else keyline(c,row==1?7:5,row==1?2:0,0);
  }
  until(c,P_KEY_POLL,10000000);assert(ata_write==(!strcmp(argv[5],"menu-3-repair-confirm")?1:test_cross_delete?2:(!strcmp(argv[5],"menu-1-delete"))));if(test_cross_delete)assert(flush_done==2&&flush_issued==2);
 }else{
 tap(c,7,3,0,P_CREATE_PROMPT);until(c,P_CREATE_TYPE,2000000);tick(c,1000);shot(c,"create.scr");
 if(test_active||test_format){
  keyline(c,6,test_format?3:0,0); // A
  keyline(c,4,1,0); // row 2
  if(!reached_confirm)until(c,P_CREATE_CONFIRM,20000000);
  shot(c,"confirm.scr");
  assert(!ata_write&&memRd(c->mem,P_UI_RESULT)==0xa6);
  if(!strcmp(argv[5],"active-cancel")||!strcmp(argv[5],"format-cancel"))keyline(c,5,0,0);
  else {allow_write=1;keyline(c,2,4,0);until(c,P_KEY_POLL,20000000);assert(memRd(c->mem,P_UI_RESULT)==0xa5&&ata_write==2&&flush_done==2);allow_write=0;}
  until(c,P_KEY_POLL,20000000);
 }else{
 if(!strcmp(argv[5],"H-ui")||test_cross_h)keyline(c,1,4,0);else keyline(c,6,4,0);
 keyline(c,4,0,0); // 1
 keyline(c,0,3,0);keyline(c,5,2,0);keyline(c,5,1,0); // new
 keyline(c,1,0,0);
 if(!reached_list)until(c,P_LIST_WAIT,20000000);tick(c,1000);shot(c,"ranges.scr");
 if(!strcmp(argv[5],"H-ui")){
  assert(memRd(c->mem,0x8200)==1&&!ata_write);
  keyline(c,4,0,0);
  if(!reached_confirm)until(c,P_CREATE_CONFIRM,20000000);
  assert(memRd(c->mem,0xaa32)==1&&memRd(c->mem,0xaa51)==4&&memRd(c->mem,0xaa54)==3&&memRd(c->mem,0xaa55)==9);
  keyline(c,5,0,0);until(c,P_KEY_POLL,20000000);
 }else if(!strcmp(argv[5],"list-cancel")||!strcmp(argv[5],"list-empty")){
  assert(memRd(c->mem,0x8200)==(!strcmp(argv[5],"list-empty")?0:2)&&!ata_write);
  keyline(c,5,0,0);until(c,P_KEY_POLL,20000000);assert(!ata_write);
 }else if(!strcmp(argv[5],"page-cancel")){
  assert(memRd(c->mem,0x8200)==6&&!ata_write);
  keyline(c,0,3,0);assert(memRd(c->mem,0x8201)==4);shot(c,"ranges-page2.scr");
  keyline(c,2,0,0);assert(memRd(c->mem,0x8201)==0);
  keyline(c,0,3,0);assert(memRd(c->mem,0x8201)==4);
  keyline(c,4,0,0);
  if(!reached_confirm)until(c,P_CREATE_CONFIRM,20000000);tick(c,1000);
  assert(memRd(c->mem,P_UI_RESULT)==0xa6&&!ata_write);
  assert(memRd(c->mem,0xaa50)==0&&memRd(c->mem,0xaa51)==22&&memRd(c->mem,0xaa54)==0&&memRd(c->mem,0xaa55)==24);
  keyline(c,5,0,0);until(c,P_KEY_POLL,20000000);assert(!ata_write);
 }else if(test_cross_h){
  assert(memRd(c->mem,0x8200)==1&&!ata_write);
  keyline(c,4,0,0);
  if(!reached_confirm)until(c,P_CREATE_CONFIRM,20000000);
  assert(memRd(c->mem,P_UI_RESULT)==0xa6&&memRd(c->mem,0xaa32)==1&&!ata_write);
  assert(memRd(c->mem,0xaa50)==0&&memRd(c->mem,0xaa51)==4&&memRd(c->mem,0xaa54)==3&&memRd(c->mem,0xaa55)==9);
  allow_write=1;keyline(c,2,4,0);until(c,P_KEY_POLL,30000000);
  assert(memRd(c->mem,P_UI_RESULT)==0xa5&&ata_write==4&&data_out==2048&&flush_done==4&&flush_issued==4);
  allow_write=0;shot(c,"created.scr");
 }else if(test_cross_insert){
  assert(memRd(c->mem,0x8200)==1&&!ata_write);
  keyline(c,4,0,0);
  if(!reached_confirm)until(c,P_CREATE_CONFIRM,20000000);
  assert(memRd(c->mem,P_UI_RESULT)==0xa6&&!ata_write);
  assert(memRd(c->mem,0xaa50)==0&&memRd(c->mem,0xaa51)==4&&memRd(c->mem,0xaa54)==0&&memRd(c->mem,0xaa55)==6);
  allow_write=1;keyline(c,2,4,0);until(c,P_KEY_POLL,20000000);
  assert(memRd(c->mem,P_UI_RESULT)==0xa5&&ata_write==2&&data_out==1024&&flush_done==2&&flush_issued==2);
  allow_write=0;shot(c,"created.scr");
 }else{
 assert(memRd(c->mem,0x8200)==2&&!ata_write);
 keyline(c,4,1,0); // 2nd range
 if(!reached_confirm)until(c,P_CREATE_CONFIRM,20000000);tick(c,1000);shot(c,"preview.scr");
 assert(memRd(c->mem,P_UI_RESULT)==0xa6&&!ata_write);
 assert(memRd(c->mem,0xaa50)==0&&memRd(c->mem,0xaa51)==12&&memRd(c->mem,0xaa54)==0&&memRd(c->mem,0xaa55)==14);
 if(!strcmp(argv[5],"gap-cancel")){
  keyline(c,5,0,0);until(c,P_KEY_POLL,20000000);assert(!ata_write);
 }else if(!strcmp(argv[5],"gap-stale")){
  // Change only the predecessor's extent on the independent test fixture.
  FILE*f=c->ide->master->file;assert(fseek(f,33*512+16+6,SEEK_SET)==0&&fputc(1,f)!=EOF&&fputc(2,f)!=EOF&&!fflush(f));
  keyline(c,2,4,0);if(!reached_error)until(c,0xa94c,2000000);tick(c,1000);
  assert(memRd(c->mem,P_UI_RESULT)==0xe4&&!ata_write);
  keyline(c,5,0,0);until(c,P_KEY_POLL,20000000);
 }else if(!strcmp(argv[5],"gap-then-append")){
  keyline(c,5,0,0);until(c,P_KEY_POLL,20000000);assert(!ata_write);
  reached_confirm=0;tap(c,7,3,0,P_CREATE_PROMPT);until(c,P_CREATE_TYPE,2000000);tick(c,1000);
  keyline(c,2,2,0);keyline(c,4,0,0); // I, 1
  keyline(c,0,3,0);keyline(c,5,2,0);keyline(c,5,1,0);keyline(c,1,0,0);
  if(!reached_confirm)until(c,P_CREATE_CONFIRM,20000000);tick(c,1000);
  assert(memRd(c->mem,P_UI_RESULT)==0xa6&&!ata_write);
  assert(memRd(c->mem,0xaa50)==0&&memRd(c->mem,0xaa51)==18&&memRd(c->mem,0xaa54)==0&&memRd(c->mem,0xaa55)==20);
  keyline(c,5,0,0);until(c,P_KEY_POLL,20000000);
 }else{
  allow_write=1;keyline(c,2,4,0);until(c,P_KEY_POLL,20000000);
  assert(memRd(c->mem,P_UI_RESULT)==0xa5&&ata_write==1&&data_out==512);
  allow_write=0;shot(c,"created.scr");
 }
 }
 }
 }
 }
 // Verify both loaded copy modules remained intact through all UI operations.
 const Chunk*overlay=&chunks[sizeof chunks/sizeof *chunks-1];
 assert(overlay->address==0xb000&&!overlay->packed);
 for(unsigned i=0;i<overlay->size;i++)assert(memRd(c->mem,overlay->address+i)==trd[4096+overlay->offset+i]);
 puts("OVERLAY bytes intact before exit");
 // Quit via the real browser Q to native firmware cold entry.
 key(c,5,0,0);tick(c,50000);comp_kbd_release(c);
 until(c,0x3683,4000000);
 assert(native_return&&c->p7FFD==7&&rom2(c,0x3683)&&!memcmp(c->mem->romData,stock_rom,sizeof stock_rom));
 for(unsigned b=8;b<64;b++)assert(!memcmp(c->mem->ramData+b*16384,preserved+b*16384,16384)&&!watch_writes[b]);
 printf("PASS mode=%s fdc_cmds=%u fdc_read=%u ata_read=%u ATA_WRITE=%u FDC_WRITE=%u ROM_DIFF=0 RAM8_63_DIFF=0 D_CANARIES=2 native_menu=1\n",argv[5],fdc_cmds,fdc_reads,ata_read,ata_write,fdc_write);
 ideCloseFiles(c->ide);
 return 0;
}
