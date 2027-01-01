/* Lab86: stock Z80 #3D13 ABI and read-only IDE prototype.
 * Only synthetic images; host never emulates virtual reads at port level. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <assert.h>
#include "spectrum.h"
#include "cpu/Z80/z80.h"
#include "filetypes/filetypes.h"
#include "croc_model.h"
static unsigned long fdc_reads,fdc_commands,fdc_ports,ata_read,ata_identify,ata_data;
static unsigned int last_lba[512];
static int trace,probe;
static unsigned char saved_rom[524288],saved_high[56*16384];
static unsigned int gate_rom,gate_ram;
static unsigned int af(Computer*c){return ((cpu_get_reg(c->cpu,"A",NULL)&255)<<8)|(cpu_get_flag(c->cpu)&255);}
static void out(Computer*c,int p,int v) {
 if(c->flgBDI&&((p&255)==0x1f||(p&255)==0xff||(p&255)==0x3f||(p&255)==0x5f||(p&255)==0x7f)){
  if(trace)fdc_ports++;
  if((p&255)==0x1f){
   if(trace){fdc_commands++;if((v&0xe0)==0x80)fdc_reads++;printf("FDC cmd=%02x PC=%04x\n",v,cpu_get_pc(c->cpu));}
   if(trace)assert((v&0xe0)!=0xa0&&(v&0xf0)!=0xf0);
  }
 }
 if((p&255)==0xf0&&p==0x80f0){
  assert(v==0x20||v==0xec||(!trace&&(v==0x91||(v&0xf0)==0x10)));
  if(trace){
   assert(!c->flgDOS&&!c->flgBDI&&cpu_get_pc(c->cpu)>=0x8a20&&cpu_get_pc(c->cpu)<0x8c00);
   ATADev*d=c->ide->master;
   if(v==0x20){unsigned lba=d->reg.sec+((unsigned)d->reg.cyl<<8)+((unsigned)(d->reg.head&15)<<24);
    assert(ata_read<512&&(d->reg.head&HDF_LBA)&&!(d->reg.head&HDF_DRV)&&d->reg.count==1);
    last_lba[ata_read++]=lba;printf("ATA READ LBA=%u PC=%04x\n",lba,cpu_get_pc(c->cpu));}
   else if(v==0xec)ata_identify++;
  }
 }
 assert(p!=0x8010&&p!=0x8011);
 croc_out(c,p,v);
}
static int in(Computer*c,int p){if(trace&&(p==0x8010||p==0x8011)){assert(!c->flgDOS&&!c->flgBDI);ata_data++;}if(trace&&c->flgBDI&&((p&255)==0x1f||(p&255)==0xff||(p&255)==0x3f||(p&255)==0x5f||(p&255)==0x7f))fdc_ports++;return croc_in(c,p);}
static void tick(Computer*c,unsigned n){while(n--){int pc=cpu_get_pc(c->cpu);if(trace&&probe&&(pc==0x3cfdu||pc==0x283c||pc==0x1e3d||pc==0x34b2||pc==0x1e70||pc==0x3e63||pc==0x3f13||pc==0x0201||pc==0x01d3)){
 printf("TRACE pc=%04x AF=%04x BC=%04x DE=%04x HL=%04x SP=%04x drive=%u DOS=%d P7=%02x\n",pc,af(c),cpu_get_reg(c->cpu,"BC",NULL),cpu_get_reg(c->cpu,"DE",NULL),cpu_get_reg(c->cpu,"HL",NULL),cpu_get_sp(c->cpu),memRd(c->mem,0x5cf6),c->flgDOS,c->p7FFD);
 }
 int ram=trace&&pc==0x8a20,rom=trace&&pc==0x3d8e;
 if(ram)assert(c->flgDOS); if(rom)assert(!c->flgDOS);
 compExec(c);
 if(ram){assert(!c->flgDOS);gate_ram++;}if(rom){assert(c->flgDOS);gate_rom++;}
 }}
static void key(Computer*c,int row,int bit,int shift){comp_kbd_release(c);c->keyb->map[row]&=~(1<<bit);if(shift)c->keyb->map[7]&=~1;tick(c,100000);comp_kbd_release(c);tick(c,2000000);}
static void get(const char*p,void*b,size_t n){FILE*f=fopen(p,"rb");assert(f&&fread(b,1,n,f)==n&&fgetc(f)==EOF);fclose(f);}
int main(int argc,char**argv){
 assert(argc==9); // ROM, floppy or -, HDI or -, drive, track, sector, count, command.
 unsigned drive=strtoul(argv[4],0,0),track=strtoul(argv[5],0,0),sector=strtoul(argv[6],0,0),count=strtoul(argv[7],0,0),cmd=strtoul(argv[8],0,0);assert(drive<4&&track<256&&sector<256&&count>0&&count<64);
 Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);
 get(argv[1],c->mem->romData,524288);
 HardWare hw=*c->hw;hw.mapMem=croc_map;hw.out=out;hw.in=in;c->hw=&hw;c->reg[510]=0;c->reg[511]=0;
 vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);
 difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);c->ide->master->type=IDE_ATA;c->ide->master->hasLBA=1;
 if(strcmp(argv[3],"-")){ideSetImage(c->ide,IDE_MASTER,argv[3]);assert(c->ide->master->file);fclose(c->ide->master->file);c->ide->master->file=fopen(argv[3],"rb");assert(c->ide->master->file);}
 compReset(c,RES_SHADOW);if(strcmp(argv[2],"-")){assert(loadTRD(c,argv[2],drive)==ERR_OK);c->dif->fdc->flop[drive]->protect=1;}
 comp_kbd_release(c);tick(c,2000000);
 assert(c->p7FFD==7);key(c,3,4,1);key(c,1,0,0);tick(c,8000000);
 if(strcmp(argv[2],"-")&&drive==0){
  int e=memRd(c->mem,0x5c59)+256*memRd(c->mem,0x5c5a);
  unsigned char tok[]={0xcf,13,0x80};for(int j=0;j<3;j++)memWr(c->mem,e+j,tok[j]);
  int addrs[]={0x5c5b,0x5c61,0x5c63,0x5c65};
  for(int j=0;j<4;j++){int n=e+(j==0?1:3);memWr(c->mem,addrs[j],n&255);memWr(c->mem,addrs[j]+1,n>>8);}
  key(c,1,0,0);tick(c,25000000);
 }
 printf("SYS 5cc8=%02x 5cfa=%02x 5d16=%02x 5d0f=%02x\n",memRd(c->mem,0x5cc8),memRd(c->mem,0x5cfa),memRd(c->mem,0x5d16),memRd(c->mem,0x5d0f));
 printf("TRDOS ready PC=%04x SP=%04x DOS=%d ROM=%d P7=%02x drive=%u\n",cpu_get_pc(c->cpu),cpu_get_sp(c->cpu),c->flgDOS,c->flgROM,c->p7FFD,memRd(c->mem,0x5cf6));
 // Only RAM probe code and destination; no ROM/IDE/FDC substitution.
 const unsigned char code[]={0xcd,0x13,0x3d,0x76};for(unsigned i=0;i<sizeof code;i++)memWr(c->mem,0x8000+i,code[i]);
 for(unsigned i=0;i<count*256;i++)memWr(c->mem,0x9000+i,0xCC);
 // Drive selection is a fixture (not a claim of actual mounting).
 memWr(c->mem,0x5cf6,drive);memWr(c->mem,0x5cf7,0);
 cpu_set_reg(c->cpu,"BC",(count<<8)|cmd);cpu_set_reg(c->cpu,"DE",(track<<8)|sector);cpu_set_reg(c->cpu,"HL",0x9000);cpu_set_reg(c->cpu,"SP",0x8ff0);
 memcpy(saved_rom,c->mem->romData,sizeof saved_rom);memcpy(saved_high,c->mem->ramData+8*16384,sizeof saved_high);
 cpu_set_pc(c->cpu,0x8000);trace=1;probe=getenv("TRACE")!=NULL;
 unsigned n=0;while(cpu_get_pc(c->cpu)!=0x8003&&n<50000000){tick(c,1);n++;}
 assert(!memcmp(saved_rom,c->mem->romData,sizeof saved_rom)&&!memcmp(saved_high,c->mem->ramData+8*16384,sizeof saved_high));
 assert(gate_ram==gate_rom);
 printf("RETURN pc=%04x AF=%04x BC=%04x DE=%04x HL=%04x SP=%04x steps=%u FDC_COMMANDS=%lu FDC_READ=%lu FDC_PORT=%lu ATA_READ=%lu ATA_IDENTIFY=%lu ATA_DATA=%lu RAM_GATES=%u ROM_GATES=%u ROM_DIFF=0 RAM8_63_DIFF=0\n",cpu_get_pc(c->cpu),af(c),cpu_get_reg(c->cpu,"BC",NULL),cpu_get_reg(c->cpu,"DE",NULL),cpu_get_reg(c->cpu,"HL",NULL),cpu_get_sp(c->cpu),n,fdc_commands,fdc_reads,fdc_ports,ata_read,ata_identify,ata_data,gate_ram,gate_rom);
 if(cpu_get_pc(c->cpu)!=0x8003)return 2;
 FILE*f=fopen("output.bin","wb");assert(f);for(unsigned i=0;i<count*256;i++)fputc(memRd(c->mem,0x9000+i),f);fclose(f);
 ideCloseFiles(c->ide);
 return 0;
}
