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

#define P_KEY_POLL 0x8e01
#define P_CREATE_FOUND 0xaa05
#define P_COPY_SELECT 0xab34
#define P_LEVEL 0x8fe8
#define P_COPY_DIRECTION 0xab99
#define P_COPY_CONFIRM_POLL 0xac84
#define P_COPY_STATUS 0xace8
#define P_COPY_TRACKS 0xace9
#define P_COPY_VERIFIED 0xacea
#define P_COPY_INVOKE 0xabd5
#define P_COPY_RETURN 0xac49
#define P_COPY_WAIT 0xacb6
typedef struct {unsigned address,size,offset,stored,packed;} Chunk;
#include "image-layout.h"
#include "unpack-chunk.h"
static unsigned char trd[655360],preserved[1048576],stock_rom[524288],screen0[6912],bank2[16384];
static unsigned booted,scanner,ready,native_return,fdc_cmds,fdc_reads,ata_read,ata_identify,modal,after,returned;
static unsigned last_lba[20000],pc_prev;
static unsigned watch_writes[64], ata_write, data_out, allow_write, zero_mode, manage_mode;
static int manage_cross,manage_second,manage_last,manage_stale_delete;
static int copy_mode,copy_import,copy_export,copy_active,fdc_write,fdc_at_start;
static int flush_enabled,flush_active,flush_done,flush_busy;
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
 if((p&255)==0xf0){
  if(v==0xe7){assert(flush_enabled&&copy_import&&ata_write==1280&&data_out==655360&&!flush_active&&!flush_done&&p==0x80f0);flush_active=1;flush_busy=9;return;}
  flush_active=0;
  if(v==0x30&&p==0x80f0){
   ATADev*d=c->ide->master;
   unsigned plan[]={0,1024,1025,33,32,32};
   unsigned lba=d->reg.sec+((unsigned)d->reg.cyl<<8)+((unsigned)(d->reg.head&15)<<24);
   assert(booted&&allow_write&&ata_write<(copy_import?1280:manage_mode?(manage_cross?2:1):5+zero_mode)&&(d->reg.head&HDF_LBA)&&!(d->reg.head&HDF_DRV)&&d->reg.count==1&&lba==(copy_import?1027+ata_write:manage_mode?(manage_second||manage_last?33:32+ata_write):plan[ata_write+1-zero_mode])&&data_out==ata_write*512);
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
 if(v==0xec&&p==0x80f0&&flush_enabled)c->ide->master->buf.data[167]=0x50;
}
static int in(Computer*c,int p){if(flush_active&&p==0x80f0){if(flush_busy){flush_busy--;return 0x80;} if(!flush_done){FILE*f=c->ide->master->file;assert(!fflush(f)&&!fsync(fileno(f)));flush_done=1;puts("COPY FLUSH OK");}return 0x50;}int v=croc_in(c,p);if(copy_active&&c->flgBDI&&(p&255)==0x1f&&fdc_reads-fdc_at_start<2)printf("FDC status=%02x\n",v);return v;}
static void step(Computer*c){
 int pc=cpu_get_pc(c->cpu);
 if(copy_mode&&pc==P_COPY_RETURN)printf("COPY_RETURN status=%02x slot=%u/%u range=%02x%02x left=%u reason=%02x\n",memRd(c->mem,0x4700),memRd(c->mem,0x4702),memRd(c->mem,0x4703),memRd(c->mem,0x4709),memRd(c->mem,0x4708),memRd(c->mem,0x4701),memRd(c->mem,0x4710));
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
 assert(argc==6||argc==7); copy_mode=!strncmp(argv[5],"copy-",5);copy_import=!strcmp(argv[5],"copy-import");copy_export=!strcmp(argv[5],"copy-export")||!strcmp(argv[5],"copy-protected")||!strcmp(argv[5],"copy-bootdisk");assert((argc==7)==copy_mode);
 flush_enabled=getenv("MFS_COPY_FLUSH")!=NULL;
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
  int writable=(copy_import||!strcmp(argv[5],"copy-stale")||manage_mode||!strcmp(argv[5],"create-flow")||!strcmp(argv[5],"create-zero")); zero_mode=!strcmp(argv[5],"create-zero");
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
 until(c,P_KEY_POLL,16000000);step(c);assert(copy_mode);
  assert(memRd(c->mem,0x8c00)==0xa5);
  key(c,2,0,0);tick(c,100000);comp_kbd_release(c);until(c,P_KEY_POLL,2000000);
  key(c,3,4,1);tick(c,100000);comp_kbd_release(c);until(c,P_KEY_POLL,2000000);
  key(c,1,0,0);tick(c,100000);comp_kbd_release(c);until(c,P_KEY_POLL,2000000);

  // Open actual collection slot 1, then choose virtual disk slot 0 using keyboard.
  if(!strcmp(argv[5],"copy-stock")){
   tap(c,0,2,0,0xcd31);
   for(int i=0;i<2;i++){tap(c,3,4,1,0xcd0b);step(c);until(c,0xcd31,2000000);}
   tap(c,1,0,0,P_MENU_BASE);until(c,0xa9dc,2000000);tick(c,2000);
  }
  keyline(c,4,1,0);until(c,P_KEY_POLL,2000000);assert(memRd(c->mem,P_LEVEL)==1);
  if(!strcmp(argv[5],"copy-stock")||!strcmp(argv[5],"copy-legacy-cancel"))tap(c,4,0,0,P_COPY_SELECT);
  else {key(c,3,4,1);tick(c,100000);comp_kbd_release(c);until(c,P_KEY_POLL,2000000);tap(c,1,0,0,P_COPY_SELECT);}
  if(!strcmp(argv[5],"copy-stock")){
   until(c,P_COPY_WAIT,2000000);assert(!ata_write&&!fdc_write);
   shot(c,"guard.scr");tick(c,1000);keyline(c,5,0,0);until(c,P_KEY_POLL,2000000);
  }else if(!strcmp(argv[5],"copy-legacy-cancel")){
   until(c,P_COPY_DIRECTION,2000000);tick(c,1000);
   copy_active=1;fdc_at_start=fdc_reads;
   tap(c,6,3,0,P_COPY_RETURN);
   until(c,P_COPY_CONFIRM_POLL,3000000);tick(c,1000);
   assert(memRd(c->mem,P_COPY_STATUS)==0xa6&&!ata_write&&!fdc_write);
   keyline(c,5,0,0);until(c,P_KEY_POLL,3000000);
   copy_active=0;assert(memRd(c->mem,P_LEVEL)==0);
  }else{
   until(c,P_WINDOW_COPY_POLL,2000000);shot(c,"direction.scr");
   if(copy_export){key(c,3,4,1);tick(c,100000);comp_kbd_release(c);tick(c,100000);until(c,P_WINDOW_COPY_POLL,2000000);shot(c,"direction-export.scr");}
   tick(c,1000);
   if(!strcmp(argv[5],"copy-dir-cancel")){
    unsigned reads=ata_read;
    keyline(c,5,0,0);until(c,P_KEY_POLL,2000000);
    assert(!memRd(c->mem,P_WINDOW_COPY_STATE)&&memRd(c->mem,P_LEVEL)==1&&ata_read==reads&&!ata_write&&!fdc_write);
    shot(c,"direction-cancel.scr");
    key(c,0,0,1);tick(c,100000);comp_kbd_release(c);until(c,P_KEY_POLL,3000000);
    assert(memRd(c->mem,P_LEVEL)==0);
    goto copy_finished;
   }
   copy_active=1;fdc_at_start=fdc_reads;
   tap(c,1,0,0,P_COPY_RETURN);
   until(c,P_WINDOW_COPY_CONFIRM,3000000);
   assert(memRd(c->mem,P_COPY_STATUS)==0xa6&&!ata_write&&!fdc_write&&fdc_reads==fdc_at_start);
   shot(c,"confirm.scr");tick(c,1000);
   if(!strcmp(argv[5],"copy-cancel"))keyline(c,5,0,0);
   else{
    if(!strcmp(argv[5],"copy-stale")){
      FILE*f=c->ide->master->file;assert(fseek(f,(1024+1)*512+10,SEEK_SET)==0&&fputc('x',f)!=EOF&&!fflush(f));
    }
    else if(strcmp(argv[5],"copy-bootdisk")){
      // Physical media swap happens only at confirmation; no RAM injection.
      if(strcmp(argv[6],"none")){
       struct stat st;char p[PATH_MAX],cwd[PATH_MAX];
       assert(!lstat(argv[6],&st)&&S_ISREG(st.st_mode)&&st.st_nlink==1&&st.st_size==655360&&realpath(argv[6],p)&&getcwd(cwd,sizeof cwd)&&!strncmp(p,cwd,strlen(cwd))&&p[strlen(cwd)]=='/');
       assert(loadTRD(c,argv[6],0)==ERR_OK);
       c->dif->fdc->flop[0]->protect=!copy_export||!strcmp(argv[5],"copy-protected");
      }else flp_eject(c->dif->fdc->flop[0]);
    }else {assert(loadTRD(c,argv[3],0)==ERR_OK);c->dif->fdc->flop[0]->protect=0;}
    if(strcmp(argv[5],"copy-stale"))tick(c,1000000);allow_write=copy_import;tap(c,2,4,0,P_COPY_INVOKE);
    until(c,P_WINDOW_COPY_RESULT_WAIT,1500000000U);
    unsigned status=memRd(c->mem,P_COPY_STATUS),tracks=memRd(c->mem,P_COPY_TRACKS),verified=memRd(c->mem,P_COPY_VERIFIED)+256*memRd(c->mem,P_COPY_VERIFIED+1);
    printf("COPY status=%02x tracks=%u verified=%u fdc_write=%u fdc_read=%u ata_write=%u\n",status,tracks,verified,fdc_write,fdc_reads-fdc_at_start,ata_write);
    if(copy_import||!strcmp(argv[5],"copy-export")){
     assert(status==0xa5&&tracks==160&&verified==1280&&flush_done==(copy_import&&flush_enabled));
     assert(copy_import?(ata_write==1280&&data_out==655360&&fdc_write==0&&fdc_reads-fdc_at_start==2560):(ata_write==0&&fdc_write==2560&&fdc_reads-fdc_at_start==5120));
     if(copy_export)assert(saveTRD(c,argv[6],0)==ERR_OK);
    }else assert(status>=0xe0&&!ata_write&&!fdc_write);
    shot(c,"result.scr");tick(c,1000);allow_write=0;keyline(c,5,0,0);
   }
   until(c,P_KEY_POLL,3000000);copy_active=0;assert(memRd(c->mem,P_LEVEL)==0);
  }
copy_finished:
  shot(c,"copy-back.scr");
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
