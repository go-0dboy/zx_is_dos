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
static unsigned char before[1024*1024];
static unsigned envn(const char *s,unsigned d){const char*v=getenv(s);return v?strtoul(v,0,0):d;}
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
   assert(!c->flgDOS&&!c->flgBDI&&cpu_get_pc(c->cpu)>=0x5cbf&&cpu_get_pc(c->cpu)<=0x5cc2);
   ATADev*d=c->ide->master;
   if(v==0x20){unsigned lba=d->reg.sec+((unsigned)d->reg.cyl<<8)+((unsigned)(d->reg.head&15)<<24);
    assert(ata_read<512&&(d->reg.head&HDF_LBA)&&!(d->reg.head&HDF_DRV)&&d->reg.count==1);
    last_lba[ata_read++]=lba;printf("ATA READ LBA=%u PC=%04x\n",lba,cpu_get_pc(c->cpu));}
   else if(v==0xec)ata_identify++;
  }
 }
 assert(p!=0x8010&&p!=0x8011);
 croc_out(c,p,v);
 if(trace&&p==0x80f0&&v==0xec){
  // Stock Xpeccy omits ATA IDENTIFY words 60/61. Opt-in fixture only:
  // use the capacity that the original HDI parser installed in maxlba.
  if(getenv("ID_CAP_FIXTURE")){
   ATADev*d=c->ide->master;unsigned cap=d->maxlba;
   assert(d->file&&cap>0&&cap<=0x10000000);
   for(unsigned i=0;i<4;i++)d->buf.data[120+i]=(cap>>(8*i))&255;
  }
  if(getenv("ID106"))c->ide->master->buf.data[213]=envn("ID106",0);
  if(getenv("ID_LBA"))c->ide->master->buf.data[99]=envn("ID_LBA",0);
 }
}
static int in(Computer*c,int p){
 if(trace&&p==0x80f0&&getenv("FAIL_READ")&&ata_read==envn("FAIL_READ",0)){
  if(!getenv("FAIL_END")||ata_data==512*(1+ata_read))return 0x41;
 }
 if(trace&&p==0x80f0&&getenv("FAULT_STAGE")){
    unsigned mode=envn("FAULT_STAGE",0);
    if((mode==1&&ata_read==1)||(mode==2&&ata_identify==1&&ata_data==512)||(mode==3&&ata_read==1&&ata_data==1024))return 0x41;
 }if(trace&&(p==0x8010||p==0x8011)){assert(!c->flgDOS&&!c->flgBDI);ata_data++;}if(trace&&c->flgBDI&&((p&255)==0x1f||(p&255)==0xff||(p&255)==0x3f||(p&255)==0x5f||(p&255)==0x7f))fdc_ports++;return croc_in(c,p);}
static void tick(Computer*c,unsigned n){while(n--){int pc=cpu_get_pc(c->cpu);if(trace&&probe&&(pc==0x3cfdu||pc==0x283c||pc==0x1e3d||pc==0x34b2||pc==0x1e70||pc==0x3e63||pc==0x3f13||pc==0x0201||pc==0x01d3)){
 printf("TRACE pc=%04x AF=%04x BC=%04x DE=%04x HL=%04x SP=%04x drive=%u DOS=%d P7=%02x\n",pc,af(c),cpu_get_reg(c->cpu,"BC",NULL),cpu_get_reg(c->cpu,"DE",NULL),cpu_get_reg(c->cpu,"HL",NULL),cpu_get_sp(c->cpu),memRd(c->mem,0x5cf6),c->flgDOS,c->p7FFD);
 }
 if(trace&&getenv("DEBUG")&&(pc==3023||pc==3167||pc==3335||pc==3322||pc==2962))printf("DEBUG pc=%04x AF=%04x BC=%04x DE=%04x HL=%04x IX=%04x\n",pc,af(c),cpu_get_reg(c->cpu,"BC",0),cpu_get_reg(c->cpu,"DE",0),cpu_get_reg(c->cpu,"HL",0),cpu_get_reg(c->cpu,"IX",0));
 int ram=trace&&pc==0x5cbf,rom=trace&&pc==0x3d30;
 if(ram)assert(c->flgDOS); if(rom)assert(!c->flgDOS);
 compExec(c);
 if(ram){assert(!c->flgDOS);gate_ram++;}if(rom){assert(c->flgDOS);gate_rom++;}
 }}
static void key(Computer*c,int row,int bit,int shift){comp_kbd_release(c);c->keyb->map[row]&=~(1<<bit);if(shift)c->keyb->map[7]&=~1;tick(c,100000);comp_kbd_release(c);tick(c,2000000);}
static void get(const char*p,void*b,size_t n){FILE*f=fopen(p,"rb");assert(f&&fread(b,1,n,f)==n&&fgetc(f)==EOF);fclose(f);}
int main(int argc,char**argv){
 assert(argc==5); // ROM, HDI or -, LBA (unused), guest code
 unsigned origin=envn("ORIGIN",0xa000);
 unsigned lba=strtoul(argv[3],0,0),half=envn("HALF",0),dest=envn("DEST",0x9000),sp=envn("SP",0x8ff0),iff=envn("IFF",0);
 Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);
 get(argv[1],c->mem->romData,524288);
 HardWare hw=*c->hw;hw.mapMem=croc_map;hw.out=out;hw.in=in;c->hw=&hw;c->reg[510]=0;c->reg[511]=0;
 vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);
 difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);c->ide->master->type=IDE_ATA;c->ide->master->hasLBA=1;
 if(strcmp(argv[2],"-")){ideSetImage(c->ide,IDE_MASTER,argv[2]);assert(c->ide->master->file);fclose(c->ide->master->file);c->ide->master->file=fopen(argv[2],"rb");assert(c->ide->master->file);}
 compReset(c,RES_SHADOW);comp_kbd_release(c);tick(c,2000000);
 assert(c->p7FFD==7);key(c,3,4,1);key(c,1,0,0);tick(c,8000000);
 printf("SYS 5cc8=%02x 5cfa=%02x 5d16=%02x 5d0f=%02x\n",memRd(c->mem,0x5cc8),memRd(c->mem,0x5cfa),memRd(c->mem,0x5d16),memRd(c->mem,0x5d0f));
 printf("TRDOS ready PC=%04x SP=%04x DOS=%d ROM=%d P7=%02x drive=%u\n",cpu_get_pc(c->cpu),cpu_get_sp(c->cpu),c->flgDOS,c->flgROM,c->p7FFD,memRd(c->mem,0x5cf6));
 const unsigned char code[]={0xcd,origin&255,origin>>8,0x76};for(unsigned i=0;i<sizeof code;i++)memWr(c->mem,0x8000+i,code[i]);
 // Destination and former fixed scratch canaries (do not touch the active SP).
 for(unsigned i=0;i<576;i++)memWr(c->mem,(dest+i)&0xffff,0xcc);
 FILE*g=fopen(argv[4],"rb");assert(g);unsigned address=origin;int byte;while((byte=fgetc(g))!=EOF){assert(address<65536);memWr(c->mem,address++,byte);}fclose(g);
 memWr(c->mem,0x5cbf,0x37);memWr(c->mem,0x5cc0,0x92);memWr(c->mem,0x5cc1,0x7a);
 cpu_set_reg(c->cpu,"BC",dest);cpu_set_reg(c->cpu,"DE",lba>>16);cpu_set_reg(c->cpu,"HL",lba&65535);cpu_set_reg(c->cpu,"SP",sp);
 cpu_set_reg(c->cpu,"A",half);cpu_set_reg(c->cpu,"IX",0x1234);cpu_set_reg(c->cpu,"IY",0x5c3a);c->cpu->flgIFF1=c->cpu->flgIFF2=iff;
 memcpy(saved_rom,c->mem->romData,sizeof saved_rom);memcpy(before,c->mem->ramData,sizeof before);
 uint32_t t0=c->tickCount;
 cpu_set_pc(c->cpu,0x8000);trace=1;
 unsigned n=0;while(cpu_get_pc(c->cpu)!=0x8003&&n<5000000){tick(c,1);n++;}
 assert(!memcmp(saved_rom,c->mem->romData,sizeof saved_rom));
 unsigned diffs=0,unexpected=0;
 for(unsigned i=0;i<sizeof before;i++)if(before[i]!=c->mem->ramData[i]){
   diffs++;
   unsigned address=0xfffff;
   // fixed 5,2, and bank from p7FFD as used in croc_model.
   unsigned bank=i/16384;unsigned off=i%16384;
   if(bank==5)address=0x4000+off;else if(bank==2)address=0x8000+off;else if(bank==((c->p7FFD&7)|((c->p7FFD&0xe0)>>2)))address=0xc000+off;
   if(!((address>=dest&&address<dest+576)||(address>=sp-192&&address<sp)))unexpected++;
 }
 printf("RETURN LBA=%08x pc=%04x A=%02x CY=%d SP=%04x IX=%04x IY=%04x IFF=%u/%u P7=%02x ATA_READ=%lu ATA_IDENTIFY=%lu ATA_DATA=%lu FDC=%lu GATES=%u/%u MEMORY_CHANGED=%u UNEXPECTED=%u STUB=%02x%02x%02x T=%u\n",((unsigned)cpu_get_reg(c->cpu,"DE",0)<<16)|(unsigned)cpu_get_reg(c->cpu,"HL",0),cpu_get_pc(c->cpu),cpu_get_reg(c->cpu,"A",0),cpu_get_flag(c->cpu)&1,cpu_get_sp(c->cpu),cpu_get_reg(c->cpu,"IX",0),cpu_get_reg(c->cpu,"IY",0),c->cpu->flgIFF1,c->cpu->flgIFF2,c->p7FFD,ata_read,ata_identify,ata_data,fdc_ports,gate_ram,gate_rom,diffs,unexpected,memRd(c->mem,0x5cbf),memRd(c->mem,0x5cc0),memRd(c->mem,0x5cc1),(uint32_t)c->tickCount-t0);
 FILE*f=fopen("output.bin","wb");assert(f);for(int i=0;i<576;i++)fputc(memRd(c->mem,(dest+i)&0xffff),f);fclose(f);ideCloseFiles(c->ide);return cpu_get_pc(c->cpu)!=0x8003;
}
