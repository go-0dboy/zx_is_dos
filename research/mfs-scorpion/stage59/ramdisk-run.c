/* Lab59: real TR-DOS C=1/5/6 calls on the emulated RAM disk D.
   No HDD attached, no physical FDD writes, no host write to ROM. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
#include "spectrum.h"
#include "cpu/Z80/z80.h"
#include "filetypes/filetypes.h"
#include "croc_model.h"
#include "regions.h"
static unsigned char rom[524288],save[1048576],expected[256], diskdata[3][256];
static unsigned armed, candidate, manager_active, mfs_entry, mfs_return, fdc, writes, guard_reads, d_calls, ata_reads, attached;
static unsigned targets[]={0x0102,0x0407,0x9f0e};
static void out(Computer*c,int p,int v){
 if((p&255)==0xf0){
  if(v==0x20||v==0x21)ata_reads++;
  if(!((manager_active||attached)&&(v==0xec||v==0x20||v==0x21||(!manager_active&&(v==0x91||(v&0xf0)==0x10))))){fprintf(stderr,"ATA rejected %04x %02x\n",p,v);exit(99);}
 }
 if(c->flgBDI&&(p&255)==0x1f){
  if((v&0xe0)==0xa0||(v&0xf0)==0xf0){writes++;fprintf(stderr,"FDC write rejected\n");exit(98);}
  if(armed){fdc++;assert(v==0xd0);}
 }
 croc_out(c,p,v);
}
static int readmem(Computer*c,int a,int m){
 int v=stdMRd(c,a,m);xAdr p=mem_get_xadr(c->mem,a);
 if(candidate&&!manager_active&&p.type==MEM_ROM&&patched_offset(p.abs)){
  guard_reads++;fprintf(stderr,"Unexpected patched ROM read %04x PC=%04x\n",p.abs,cpu_get_pc(c->cpu));exit(97);
 }
 return v;
}
static void step(Computer*c){
 int pc=cpu_get_pc(c->cpu);xAdr a=mem_get_xadr(c->mem,pc);
 if(candidate&&pc==0x2885&&a.type==MEM_ROM&&a.abs/16384==2){manager_active=1;}
 if(manager_active&&pc==0xd600&&c->p7FFD==0x16)mfs_entry=1;
 if(manager_active&&mfs_entry&&pc==0&&a.type==MEM_ROM&&a.abs/16384==2){manager_active=0;mfs_return=1;}
 if(armed&&pc==0x355e&&a.type==MEM_ROM&&a.abs/16384==1)d_calls++;
 compExec(c);
}
static void tick(Computer*c,unsigned n){while(n--)step(c);}
static void tap(Computer*c,int r,int bit,int shift){
 comp_kbd_release(c);c->keyb->map[r]&=~(1<<bit);if(shift)c->keyb->map[7]&=~1;
 tick(c,100000);comp_kbd_release(c);tick(c,2000000);
}
static void trdos(Computer*c){tap(c,3,4,1);tap(c,1,0,0);tick(c,3000000);printf("TRDOS menu PC=%04x P7=%02x DOS=%d\n",cpu_get_pc(c->cpu),c->p7FFD,c->flgDOS);fflush(stdout);}
static void bios(Computer*c,int op,int tracksector,int buf){
 /* CPU enters the stock #3D13 M1 gateway. Guest ROM owns sector copying. */
 const unsigned char code[]={0xcd,0x13,0x3d,0x76};
 for(unsigned i=0;i<sizeof code;i++)memWr(c->mem,0x8000+i,code[i]);
 cpu_set_reg(c->cpu,"A",3);cpu_set_reg(c->cpu,"BC",0x100|op);
 cpu_set_reg(c->cpu,"DE",tracksector);cpu_set_reg(c->cpu,"HL",buf);
 cpu_set_reg(c->cpu,"SP",0xbff0);c->cpu->flgHALT=0;cpu_set_pc(c->cpu,0x8000);
 armed=1;unsigned n=0;
 while(n<3000000&&cpu_get_pc(c->cpu)!=0x8003){step(c);n++;}
 armed=0;
 printf("BIOS C=%d DE=%04x steps=%u PC=%04x SP=%04x drive=%02x pag=%02x\n",op,tracksector,n,cpu_get_pc(c->cpu),cpu_get_sp(c->cpu),memRd(c->mem,0x5cf6),c->p7FFD);fflush(stdout);
 assert(n<3000000&&cpu_get_sp(c->cpu)==0xbff0&&memRd(c->mem,0x5cf6)==3);
}
static unsigned offset(unsigned de){
 unsigned tr=de>>8,sec=de&255,a=(~tr)&255,ix=((a>>1)|(a<<7))&254;
 unsigned page=rom[0x4000+0x378a+ix+1];
 unsigned bank=(page&7)|((page&0xe0)>>2);
 assert(bank>=8&&bank<64&&sec<16);
 return bank*16384+(((tr&3)*16+sec)*256);
}
int main(int argc,char**argv){
 assert(argc==4||argc==5);attached=argc==5;
 FILE*f=fopen(argv[1],"rb");assert(f&&fread(rom,1,sizeof rom,f)==sizeof rom&&fgetc(f)==EOF);fclose(f);
 candidate=atoi(argv[3]);
 Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);
 memcpy(c->mem->romData,rom,sizeof rom);HardWare h=*c->hw;h.mapMem=croc_map;h.out=out;h.in=croc_in;h.mrd=readmem;h.mwr=stdMWr;c->hw=&h;
 c->reg[510]=c->reg[511]=0;vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);
 difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);c->ide->master->type=IDE_ATA;c->ide->master->hasLBA=1;
 if(attached){ideSetImage(c->ide,IDE_MASTER,argv[4]);assert(c->ide->master->file);fclose(c->ide->master->file);c->ide->master->file=fopen(argv[4],"rb");assert(c->ide->master->file);}
 compSetBaseFrq(c,3.5);compSetTurbo(c,1);
 compReset(c,RES_SHADOW);assert(loadTRD(c,argv[2],0)==ERR_OK);c->dif->fdc->flop[0]->protect=1;comp_kbd_release(c);tick(c,2000000);
 trdos(c);bios(c,1,0,0xa000);
 for(unsigned j=0;j<3;j++){
  for(unsigned i=0;i<256;i++){diskdata[j][i]=(i*73+j*41+0x81)&255;memWr(c->mem,0xa000+i,diskdata[j][i]);}
  memcpy(save,c->mem->ramData,sizeof save);unsigned o=offset(targets[j]);bios(c,6,targets[j],0xa000);
  assert(!memcmp(c->mem->ramData+o,diskdata[j],256));
  memcpy(save+o,diskdata[j],256);
  assert(!memcmp(c->mem->ramData+8*16384,save+8*16384,sizeof save-8*16384));
  printf("WRITE target=%04x bank=%u offset=%04x only_expected_sector=1\n",targets[j],o/16384,o%16384);
  for(unsigned i=0;i<256;i++)memWr(c->mem,0xa000+i,0);
  bios(c,5,targets[j],0xa000);
  for(unsigned i=0;i<256;i++)assert(memRd(c->mem,0xa000+i)==diskdata[j][i]);
 }
 memcpy(save,c->mem->ramData,sizeof save);
 compReset(c,RES_SHADOW);comp_kbd_release(c);tick(c,2000000);
 if(candidate){
  flp_eject(c->dif->fdc->flop[0]);
  for(int j=0;j<3;j++)tap(c,3,4,1);tap(c,1,0,0);assert(mfs_entry);if(attached){assert(ata_reads&&memRd(c->mem,0x8c00)==0xa5);puts("MFS browser reached with HDD");}
  tap(c,5,0,0);assert(mfs_return);tick(c,2000000);
  assert(loadTRD(c,argv[2],0)==ERR_OK);c->dif->fdc->flop[0]->protect=1;
 }
 assert(!memcmp(c->mem->ramData+8*16384,save+8*16384,sizeof save-8*16384));
 trdos(c);bios(c,1,0,0xa000);
 for(unsigned j=0;j<3;j++){
  for(unsigned i=0;i<256;i++)memWr(c->mem,0xa000+i,0);
  bios(c,5,targets[j],0xa000);
  for(unsigned i=0;i<256;i++)assert(memRd(c->mem,0xa000+i)==diskdata[j][i]);
 }
 assert(!memcmp(c->mem->ramData+8*16384,save+8*16384,sizeof save-8*16384));
 assert(!memcmp(c->mem->romData,rom,sizeof rom)&&!guard_reads&&!writes);
 printf("PASS mode=%s D_write=3 D_read=6 D_ROM_calls=%u RAM8_63_exact=1 FDC_WRITE=%u ATA_attached=%u ATA_READ=%u guest_FDC_force_interrupt=%u MFS_entry=%u MFS_return=%u\n",candidate?"candidate":"baseline",d_calls,writes,attached,ata_reads,fdc,mfs_entry,mfs_return);
 ideCloseFiles(c->ide);
}
