#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
#include "spectrum.h"
#include "cpu/Z80/z80.h"
#include "filetypes/filetypes.h"
#include "../stage22/croc_model.h"
#include "../stage33/nav.h"
#include "../stage33/parent.h"
typedef struct {unsigned address,size,offset;} Chunk;
#include "image-layout.h"
static unsigned char trd[655360],preserved[1048576],stock_rom[524288],screen0[6912],bank2[16384];
static unsigned booted,scanner,ready,native_return,fdc_cmds,fdc_reads,ata_read,ata_identify,modal,after,returned;
static unsigned last_lba[64],pc_prev;
static unsigned watch_writes[64];
static int rom2(Computer*c,int a){xAdr p=mem_get_xadr(c->mem,a);return p.type==MEM_ROM&&p.abs/16384==2;}
static void get(const char*p,void*b,size_t n){FILE*f=fopen(p,"rb");assert(f&&fread(b,1,n,f)==n&&fgetc(f)==EOF);fclose(f);}
static int mread(Computer*c,int a,int m){return stdMRd(c,a,m);}
static void wr(Computer*c,int a,int v){
 xAdr p=mem_get_xadr(c->mem,a);
 if(booted&&!native_return&&p.type==MEM_RAM){unsigned b=p.abs/16384;watch_writes[b]++;assert(b==2||b==5||b==6);}
 stdMWr(c,a,v);
}
static void out(Computer*c,int p,int v){
 if(c->flgBDI&&(p&255)==0x1f){
  fdc_cmds++;
  assert((v&0xe0)!=0xa0&&(v&0xf0)!=0xf0);
  if((v&0xe0)==0x80)fdc_reads++;
 }
 assert(p!=0x8010&&p!=0x8011);
 if((p&255)==0xf0){
  if(!((!booted||p==0x80f0)&&(v==0x20||v==0xec||(!booted&&(v==0x91||(v&0xf0)==0x10))))){fprintf(stderr,"ATA OUT %04x %02x PC=%04x booted=%u\n",p,v,cpu_get_pc(c->cpu),booted);exit(99);}
  if(v==0x20&&booted){
   ATADev*d=c->ide->master;
   assert(ata_read<64&&(d->reg.head&HDF_LBA)&&!(d->reg.head&HDF_DRV)&&d->reg.count==1);
   last_lba[ata_read++]=(unsigned)d->reg.sec+((unsigned)d->reg.cyl<<8)+((unsigned)(d->reg.head&15)<<24);
  }else if(v==0xec&&booted)ata_identify++;
 }
 if(booted&&!native_return&&p==0x7ffd){assert(v==0x16||v==7);printf("PAGE %02x PC=%04x\n",v,cpu_get_pc(c->cpu));}
 croc_out(c,p,v);
}
static int in(Computer*c,int p){return croc_in(c,p);}
static void step(Computer*c){
 int pc=cpu_get_pc(c->cpu);
 if(!booted&&pc==0xd600&&c->p7FFD==0x16){
  for(unsigned i=0;i<sizeof chunks/sizeof *chunks;i++){
   const Chunk*b=&chunks[i];
   for(unsigned j=0;j<b->size;j++)if(memRd(c->mem,b->address+j)!=trd[4096+b->offset+j]){
    fprintf(stderr,"BOOT COPY mismatch address=%04x\n",b->address+j);exit(95);
   }
  }
  assert(fdc_reads);
  booted=1;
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
 pc_prev=pc;compExec(c);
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
 assert(argc==6);
 get(argv[1],stock_rom,524288);get(argv[2],stock_rom,65536);get(argv[3],trd,sizeof trd);
 Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);
 memcpy(c->mem->romData,stock_rom,sizeof stock_rom);
 HardWare hw=*c->hw;hw.mapMem=croc_map;hw.out=out;hw.in=in;hw.mwr=wr;hw.mrd=mread;c->hw=&hw;
 c->reg[510]=0;c->reg[511]=0;
 vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);
 difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);c->ide->master->type=IDE_ATA;c->ide->master->hasLBA=1;
 if(strcmp(argv[4],"none")){
  ideSetImage(c->ide,IDE_MASTER,argv[4]);assert(c->ide->master->file);fclose(c->ide->master->file);
  c->ide->master->file=fopen(argv[4],"rb");assert(c->ide->master->file);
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
 until(c,strcmp(argv[5],"valid")==0?P_KEY_POLL:BROWSER_ERROR_WAIT,10000000);step(c);
 assert(booted&&scanner&&ready);shot(c,"browser.scr");
 if(strcmp(argv[5],"valid")==0){
  assert(memRd(c->mem,0x5600)==0xa5&&memRd(c->mem,0x8c00)==0xa5);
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
 }else{
  assert(strcmp(argv[5],"absent")==0&&memRd(c->mem,0x5600)==0xe4&&memRd(c->mem,0x8c00)==0xe1);
  puts("ABSENT HDD error=E1");
 }
 // Quit via the real browser Q to native firmware cold entry.
 key(c,5,0,0);tick(c,50000);comp_kbd_release(c);
 until(c,0x3683,4000000);
 assert(native_return&&c->p7FFD==7&&rom2(c,0x3683)&&!memcmp(c->mem->romData,stock_rom,sizeof stock_rom));
 for(unsigned b=8;b<64;b++)assert(!memcmp(c->mem->ramData+b*16384,preserved+b*16384,16384)&&!watch_writes[b]);
 printf("PASS mode=%s fdc_cmds=%u fdc_read=%u ata_read=%u ATA_WRITE=0 FDC_WRITE=0 ROM_DIFF=0 RAM8_63_DIFF=0 D_CANARIES=2 native_menu=1\n",argv[5],fdc_cmds,fdc_reads,ata_read);
 ideCloseFiles(c->ide);
 return 0;
}
