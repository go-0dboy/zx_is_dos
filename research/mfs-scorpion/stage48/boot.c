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
#include "../stage22/croc_model.h"
#include "../stage33/nav.h"
#include "parent.h"
typedef struct {unsigned address,size,offset,stored,packed;} Chunk;
#include "image-layout.h"
static unsigned char trd[655360],preserved[1048576],stock_rom[524288],screen0[6912],bank2[16384];
static unsigned booted,scanner,ready,native_return,fdc_cmds,fdc_reads,ata_read,ata_identify,modal,after,returned;
static unsigned last_lba[20000],pc_prev;
static unsigned watch_writes[64], ata_write, data_out, allow_write, zero_mode, manage_mode;
static int manage_cross,manage_second,manage_last,manage_stale_delete;
static int copy_mode,copy_import,copy_export,copy_active,fdc_write,fdc_at_start;
static int rom2(Computer*c,int a){xAdr p=mem_get_xadr(c->mem,a);return p.type==MEM_ROM&&p.abs/16384==2;}
static void get(const char*p,void*b,size_t n){FILE*f=fopen(p,"rb");assert(f&&fread(b,1,n,f)==n&&fgetc(f)==EOF);fclose(f);}
static int mread(Computer*c,int a,int m){return stdMRd(c,a,m);}
static void wr(Computer*c,int a,int v){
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
}
static int in(Computer*c,int p){int v=croc_in(c,p);if(copy_active&&c->flgBDI&&(p&255)==0x1f&&fdc_reads-fdc_at_start<2)printf("FDC status=%02x\n",v);return v;}
static void step(Computer*c){
 int pc=cpu_get_pc(c->cpu);
 if(copy_mode&&pc==P_COPY_RETURN)printf("COPY_RETURN status=%02x slot=%u/%u range=%02x%02x left=%u reason=%02x\n",memRd(c->mem,0x4700),memRd(c->mem,0x4702),memRd(c->mem,0x4703),memRd(c->mem,0x4709),memRd(c->mem,0x4708),memRd(c->mem,0x4701),memRd(c->mem,0x4710));
 if(!booted&&pc==0xd600&&c->p7FFD==0x16){
  for(unsigned i=0;i<sizeof chunks/sizeof *chunks;i++){
   const Chunk*b=&chunks[i];
   unsigned char expected[16384];unsigned n=0,i=0;
   const unsigned char*src=trd+4096+b->offset;
   if(!b->packed){assert(b->size==b->stored);memcpy(expected,src,b->size);n=b->size;}
   else{
    while(i<b->stored){
     unsigned t=src[i++];if(!t){assert(i==b->stored);break;}
     if(t<128){assert(i+t<=b->stored&&n+t<=b->size);memcpy(expected+n,src+i,t);i+=t;n+=t;}
     else{assert(i<b->stored);unsigned d=((t&7)<<8)|src[i++],len=((t>>3)&15)+3;assert(d&&d<=n&&n+len<=b->size);
      while(len--){expected[n]=expected[n-d];n++;}}
    }
   }
   assert(n==b->size);
   for(unsigned j=0;j<b->size;j++)if(memRd(c->mem,b->address+j)!=expected[j]){
    fprintf(stderr,"BOOT COPY mismatch address=%04x\n",b->address+j);exit(95);
   }
  }
  assert(fdc_reads);
  booted=1;scanner=1;
  printf("BOOT TRD sectors_read_commands=%u copied_segments=%zu bytes=%u PC=%04x P7=%02x\n",fdc_reads,sizeof chunks/sizeof *chunks,Z80_PAYLOAD_BYTES,pc,c->p7FFD);
 }
 if(booted&&pc==0x4808&&!scanner){
  scanner=1;puts("SCAN started after native Z80 font decode");
 }
 if(booted&&(pc==P_KEY_POLL||pc==BROWSER_ERROR_WAIT)&&!ready){
  ready=1;printf("BROWSER scan=%02x browser=%02x ata_identify=%u ata_reads=%u\n",memRd(c->mem,0x5600),memRd(c->mem,0x8c00),ata_identify,ata_read);
 }
 if(booted&&pc==0xd400){
  assert(!modal&&c->p7FFD==0x16);
  memcpy(screen0,c->mem->ramData+5*16384,6912);
  memcpy(bank2,c->mem->ramData+2*16384,16384);
  modal=1;after=0;
 }
 if(modal&&pc==NAV_CLOSED)after=1;
 if(modal&&after&&(pc==P_KEYWAIT||pc==P_ROOT_RELOAD)){
  assert(!memcmp(screen0,c->mem->ramData+5*16384,6912)&&!memcmp(bank2,c->mem->ramData+2*16384,16384));
  assert(cpu_get_sp(c->cpu)==0xb000);
  modal=0;returned++;printf("MODAL_RETURN %u next=%04x restored_screen=1\n",returned,pc);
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
 get(argv[1],stock_rom,524288);get(argv[2],stock_rom,65536);get(argv[3],trd,sizeof trd);
 Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);
 memcpy(c->mem->romData,stock_rom,sizeof stock_rom);
 HardWare hw=*c->hw;hw.mapMem=croc_map;hw.out=out;hw.in=in;hw.mwr=wr;hw.mrd=mread;c->hw=&hw;
 c->reg[510]=0;c->reg[511]=0;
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
 assert(loadTRD(c,argv[3],0)==ERR_OK);
 c->dif->fdc->flop[0]->protect=1;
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
 // Select the second item (TR-DOS) from the stock cold-start menu.
 key(c,3,4,1);tick(c,100000);comp_kbd_release(c);tick(c,2000000);
 key(c,1,0,0);tick(c,100000);comp_kbd_release(c);tick(c,2000000);
 // TR-DOS command line, using its keyboard lexer (R = RUN).
 keyline(c,5,3,0);
 keyline(c,2,0,1);
 keyline(c,0,4,0);keyline(c,2,1,0);keyline(c,2,1,0);keyline(c,5,4,0);
 keyline(c,2,0,1);
 shot(c,"run-command.scr");
 keyline(c,1,0,0);
 until(c,(!strcmp(argv[5],"valid")||!strcmp(argv[5],"fresh-mfs")||copy_mode||manage_mode||(!strncmp(argv[5],"create-",7)&&!zero_mode))?P_KEY_POLL:BROWSER_ERROR_WAIT,10000000);step(c);
 assert(booted&&scanner&&ready);shot(c,"browser.scr");
 if(strcmp(argv[5],"valid")==0){
  assert(memRd(c->mem,0x8c00)==0xa5);
  unsigned before=ata_read;
  tap(c,0,2,0,NAV_POLL);shot(c,"modal.scr");
  tap(c,3,4,1,NAV_WAIT_RELEASE);assert(memRd(c->mem,0xe800)==1);
  until(c,NAV_POLL,2000000);
  tap(c,1,0,0,NAV_WAIT_RELEASE);assert(ata_read==before&&modal);
  until(c,NAV_POLL,2000000);
  tap(c,0,0,1,P_KEYWAIT);step(c);until(c,P_KEY_POLL,2000000);
  assert(returned==1&&!modal&&ata_read==before);
  tap(c,0,3,0,P_KEYWAIT);step(c);until(c,P_KEY_POLL,2000000);assert(memRd(c->mem,P_PAGE)==1);
  tap(c,0,2,0,NAV_POLL);tap(c,1,0,0,P_ROOT_RELOAD);step(c);until(c,P_KEY_POLL,2000000);
  assert(returned==2&&!modal&&memRd(c->mem,P_PAGE)==0&&ata_read==before+3);
  assert(last_lba[before]==0&&last_lba[before+1]==32&&last_lba[before+2]==33);
  puts("LOCAL_PARTITIONS read_lba=0,32,33; DELETE Enter ignored");shot(c,"local.scr");
 }else if(copy_mode){
  assert(memRd(c->mem,0x8c00)==0xa5);
  // Open actual collection slot 1, then choose virtual disk slot 0 using keyboard.
  keyline(c,4,1,0);until(c,P_KEY_POLL,2000000);assert(memRd(c->mem,P_LEVEL)==1);
  tap(c,4,0,0,P_COPY_SELECT);
  if(!strcmp(argv[5],"copy-stock")){
   until(c,P_COPY_WAIT,2000000);assert(!ata_write&&!fdc_write);
   shot(c,"guard.scr");tick(c,1000);keyline(c,5,0,0);until(c,P_KEY_POLL,2000000);
  }else{
   until(c,P_COPY_DIRECTION,2000000);shot(c,"direction.scr");tick(c,1000);
   copy_active=1;fdc_at_start=fdc_reads;
   tap(c,copy_export?0:6,copy_export?4:3,0,P_COPY_RETURN);
   until(c,P_COPY_CONFIRM_POLL,3000000);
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
    }else c->dif->fdc->flop[0]->protect=0;
    if(strcmp(argv[5],"copy-stale"))tick(c,1000000);allow_write=copy_import;tap(c,2,4,0,P_COPY_INVOKE);
    until(c,P_COPY_WAIT,1500000000U);
    unsigned status=memRd(c->mem,P_COPY_STATUS),tracks=memRd(c->mem,P_COPY_TRACKS),verified=memRd(c->mem,P_COPY_VERIFIED)+256*memRd(c->mem,P_COPY_VERIFIED+1);
    printf("COPY status=%02x tracks=%u verified=%u fdc_write=%u fdc_read=%u ata_write=%u\n",status,tracks,verified,fdc_write,fdc_reads-fdc_at_start,ata_write);
    if(copy_import||!strcmp(argv[5],"copy-export")){
     assert(status==0xa5&&tracks==160&&verified==1280);
     assert(copy_import?(ata_write==1280&&data_out==655360&&fdc_write==0&&fdc_reads-fdc_at_start==2560):(ata_write==0&&fdc_write==2560&&fdc_reads-fdc_at_start==5120));
     if(copy_export)assert(saveTRD(c,argv[6],0)==ERR_OK);
    }else assert(status>=0xe0&&!ata_write&&!fdc_write);
    shot(c,"result.scr");tick(c,1000);allow_write=0;keyline(c,5,0,0);
   }
   until(c,P_KEY_POLL,3000000);copy_active=0;assert(memRd(c->mem,P_LEVEL)==0);
  }
  shot(c,"copy-back.scr");
 }else if(manage_mode){
  assert(memRd(c->mem,0x8c00)==0xa5&&!memRd(c->mem,P_ROOT_EMPTY));
  int rename=!strcmp(argv[5],"manage-rename")||!strcmp(argv[5],"manage-cancel")||!strcmp(argv[5],"manage-stale")||!strcmp(argv[5],"manage-duplicate");
  int middle=!strcmp(argv[5],"manage-middle")||manage_stale_delete;
  int pad=!strcmp(argv[5],"manage-pad");
  if(manage_cross||manage_second||manage_last){
   int pages=manage_cross?7:manage_second?8:15;
   for(int i=0;i<pages;i++){tap(c,0,3,0,P_KEYWAIT);step(c);until(c,P_KEY_POLL,2000000);}
   assert(memRd(c->mem,P_PAGE)==pages);
  }
  tap(c,7,3,0,P_CREATE_PROMPT);
  until(c,P_CREATE_TYPE,2000000);tick(c,1000);
  if(rename)keyline(c,5,3,0);else keyline(c,6,2,0);
  tick(c,1000);
  keyline(c,4,manage_cross?3:manage_second?0:manage_last?2:pad?0:(rename||middle)?1:2,0);
  if(pad){
   until(c,P_KEY_POLL,2000000);assert(!ata_write);
  }else{
   if(rename){
    if(!strcmp(argv[5],"manage-duplicate")){
      keyline(c,2,2,0);keyline(c,6,1,0);keyline(c,6,2,0);keyline(c,2,1,0);keyline(c,6,1,0);
    }else{
      keyline(c,6,4,0);keyline(c,6,0,0);keyline(c,0,2,0);keyline(c,5,2,0);keyline(c,6,1,0); // games
    }
    keyline(c,1,0,0);
   }
   if(!strcmp(argv[5],"manage-duplicate")){
    tick(c,1000);assert(memRd(c->mem,P_UI_RESULT)==0xea&&!ata_write);
    tick(c,1000);keyline(c,5,0,0);
   }else{
    tick(c,1000);assert(memRd(c->mem,P_UI_RESULT)==0xa6&&!ata_write);shot(c,"preview.scr");
    if(!strcmp(argv[5],"manage-cancel"))keyline(c,5,0,0);
    else if(!strcmp(argv[5],"manage-stale")||manage_stale_delete){
      // Change one byte on the independent clone *after* preview from the host.
      // No other image or device is touched. Guard must stop before any ATA write.
      FILE*f=c->ide->master->file;assert(fseek(f,33*512+16+10,SEEK_SET)==0);assert(fputc('x',f)!=EOF);assert(!fflush(f));
      keyline(c,2,4,0);tick(c,1000);
      assert(memRd(c->mem,P_UI_RESULT)==0xea&&!ata_write);tick(c,1000);keyline(c,5,0,0);
    }else{
      allow_write=1;keyline(c,2,4,0);until(c,P_KEY_POLL,3000000);
      assert(memRd(c->mem,P_UI_RESULT)==0xa5&&ata_write==(manage_cross?2:1)&&data_out==512*ata_write);
      allow_write=0;
    }
   }
   until(c,P_KEY_POLL,3000000);
  }
  shot(c,"managed.scr");
 }else if(!strncmp(argv[5],"create-",7)){
  if(zero_mode){
   assert(memRd(c->mem,0x8c00)==0xe8&&memRd(c->mem,P_PLAN_STATUS)==1);
   tap(c,2,2,0,P_INIT_PROMPT);until(c,P_INIT_POLL,2000000);shot(c,"init-confirm.scr");
   tap(c,2,4,0,P_INIT_YES_RELEASE);allow_write=1;until(c,P_KEY_POLL,3000000);
   assert(ata_write==1&&data_out==512&&memRd(c->mem,P_INIT_RESULT)==0xa5);
   allow_write=0;
  }
  assert(memRd(c->mem,P_ROOT_EMPTY)==1);
  tap(c,7,3,0,P_CREATE_PROMPT);
  until(c,P_CREATE_TYPE,2000000);tick(c,1000);shot(c,"create.scr");
  keyline(c,5,4,0); // T
  keyline(c,4,0,0); // 1
  keyline(c,5,4,0);keyline(c,5,3,0);keyline(c,6,2,0); // trd
  keyline(c,1,0,0); // ENTER
  until(c,P_CREATE_CONFIRM,20000000);tick(c,1000);shot(c,"preflight.scr");
  assert(memRd(c->mem,P_UI_RESULT)==0xa6&&ata_write==zero_mode);
  if(!strcmp(argv[5],"create-cancel")){
    keyline(c,5,0,0);until(c,P_KEY_POLL,2000000);
    assert(memRd(c->mem,P_ROOT_EMPTY)==1&&!ata_write);
  }else{
    allow_write=1;keyline(c,2,4,0);until(c,P_KEY_POLL,20000000);
    assert(memRd(c->mem,P_UI_RESULT)==0xa5&&ata_write==4+zero_mode&&data_out==2048+512*zero_mode&&!memRd(c->mem,P_ROOT_EMPTY));
    shot(c,"collection.scr");
    tap(c,7,3,0,P_CREATE_PROMPT);
    until(c,P_CREATE_TYPE,2000000);tick(c,1000);
    keyline(c,2,2,0); // I
    keyline(c,4,0,0); // 1 -> 256 KiB
    keyline(c,2,2,0);keyline(c,6,1,0);keyline(c,6,2,0);keyline(c,2,1,0);keyline(c,6,1,0); // isdos
    keyline(c,1,0,0);
    until(c,P_CREATE_CONFIRM,20000000);tick(c,1000);assert(memRd(c->mem,P_UI_RESULT)==0xa6&&ata_write==4+zero_mode);
    keyline(c,2,4,0);until(c,P_KEY_POLL,20000000);
    assert(memRd(c->mem,P_UI_RESULT)==0xa5&&ata_write==5+zero_mode&&data_out==2560+512*zero_mode);
    allow_write=0;shot(c,"isdos.scr");
  }
 }else if(!strncmp(argv[5],"init-",5)){
  assert(memRd(c->mem,0x8c00)==0xe8);
  unsigned before=ata_read;
  if(!strcmp(argv[5],"init-dirty")){
   assert(memRd(c->mem,P_PLAN_STATUS)==2);
   key(c,2,2,0);tick(c,50000);comp_kbd_release(c);tick(c,50000);
   assert(ata_read==before&&!ata_write);
  }else{
   assert(memRd(c->mem,P_PLAN_STATUS)==1);
   tap(c,2,2,0,P_INIT_PROMPT);until(c,P_INIT_POLL,2000000);shot(c,"confirm.scr");
   assert(!ata_write&&ata_read==before);
   if(!strcmp(argv[5],"init-confirm")){
    tap(c,2,4,0,P_INIT_YES_RELEASE);allow_write=1;until(c,P_KEY_POLL,3000000);
    assert(memRd(c->mem,P_INIT_RESULT)==0xa5&&memRd(c->mem,P_INIT_VERIFIED)==1&&ata_write==1&&data_out==512&&memRd(c->mem,P_ROOT_EMPTY)==1);
    allow_write=0;shot(c,"created.scr");
   }else{
    tap(c,5,0,0,P_RETRY_RELEASE);until(c,BROWSER_ERROR_WAIT,3000000);
    assert(!ata_write&&memRd(c->mem,P_PLAN_STATUS)==1);
   }
  }
 }else if(!strcmp(argv[5],"fresh-mfs")){
  assert(memRd(c->mem,0x8c00)==0xa5&&memRd(c->mem,P_ROOT_EMPTY)==1);
  unsigned before=ata_read;
  tap(c,0,2,0,P_KEYWAIT);step(c);until(c,P_KEY_POLL,2000000);
  assert(!modal&&ata_read==before);
  puts("FRESH_MFS valid container, empty local table accepted");
 }else{
  int status=0;
  if(!strcmp(argv[5],"absent"))status=0xe1;
  else if(!strncmp(argv[5],"plan-",5))status=0xe8;
  else if(!strcmp(argv[5],"blank"))status=0xe8;
  else if(!strcmp(argv[5],"foreign"))status=0xe7;
  else if(!strcmp(argv[5],"bad-signature"))status=0xe2;
  else if(!strcmp(argv[5],"bad-root"))status=0xe5;
  assert(status&&memRd(c->mem,0x8c00)==status);
  if(!strncmp(argv[5],"plan-",5)){
   const char*m=argv[5]+5;
   unsigned spt=memRd(c->mem,P_PLAN_SPT)+256*memRd(c->mem,P_PLAN_SPT+1);
   unsigned start=0,len=0;
   for(unsigned i=0;i<4;i++){start|=(unsigned)memRd(c->mem,P_PLAN_START+i)<<(i*8);len|=(unsigned)memRd(c->mem,P_PLAN_LEN+i)<<(i*8);}
   unsigned ps=memRd(c->mem,P_PLAN_STATUS);
   if(!strcmp(m,"unsupported"))assert(ps==0&&spt==17);
   else if(!strcmp(m,"tiny"))assert(ps==0&&spt==32);
   else{
    unsigned cap=!strcmp(m,"63")?987840:501760;
    assert(spt==(!strcmp(m,"63")?63:32)&&start==spt&&len==((cap-start)&~2047u));
    unsigned dirty=!strncmp(m,"dirty-",6)&&strcmp(m,"dirty-later")!=0;
    assert(ps==(dirty?2:1));
    unsigned want[]={2,58,spt,spt+1};
    unsigned n= !strcmp(m,"dirty-2")?1:!strcmp(m,"dirty-58")?2:!strcmp(m,"dirty-root")?3:!strcmp(m,"dirty-root2")?4:4;
    assert(ata_read>=n&&last_lba[ata_read-n-1]==0);
    for(unsigned i=0;i<n;i++)assert(last_lba[ata_read-n+i]==want[i]);
   }
   printf("PLAN mode=%s status=%u spt=%u start=%u length=%u\n",m,ps,spt,start,len);
  }
  unsigned before=ata_read;
  printf("DIAG mode=%s status=%02x retry_before_reads=%u\n",argv[5],status,before);
  tap(c,5,3,0,P_RETRY_RELEASE);until(c,BROWSER_ERROR_WAIT,2000000);
  assert(memRd(c->mem,0x8c00)==status);
  if(status==0xe1)assert(ata_read==before);
  else assert(ata_read>before);
  printf("DIAG_RETRY same_status=%02x extra_reads=%u\n",status,ata_read-before);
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
