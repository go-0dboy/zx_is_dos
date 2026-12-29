/* Lab60: real TR-DOS file commands on RAM disk D.
   Optional read-only HDD; physical FDD and ATA writes forbidden. */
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
static unsigned formatted,saved,loaded,cat_entry;
static void out(Computer*c,int p,int v){
 if((p&255)==0xf0){
  if(v==0x20||v==0x21)ata_reads++;
  if(!((manager_active||attached)&&(v==0xec||v==0x20||v==0x21||(!manager_active&&(v==0x91||(v&0xf0)==0x10))))){fprintf(stderr,"ATA rejected %04x %02x\n",p,v);exit(99);}
 }
 if(c->flgBDI&&(p&255)==0x1f){
  if((v&0xe0)==0xa0||(v&0xf0)==0xf0){writes++;fprintf(stderr,"FDC write rejected\n");exit(98);}
  if(armed){fdc++;if(v!=0xd0&&fdc<20)printf("FDC non-write cmd=%02x drive=%02x PC=%04x\n",v,memRd(c->mem,0x5cf6),cpu_get_pc(c->cpu));}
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
 if(armed&&a.type==MEM_ROM&&a.abs/16384==1){
  if(pc==0x355e)d_calls++;
  if(pc==0x35d8)formatted++;
  if(pc==0x1b59)saved++;
  if(pc==0x18ab)loaded++;
 }
 compExec(c);
}
static void tick(Computer*c,unsigned n){while(n--)step(c);}
static void tap(Computer*c,int r,int bit,int shift){
 comp_kbd_release(c);c->keyb->map[r]&=~(1<<bit);if(shift)c->keyb->map[7]&=~1;
 tick(c,100000);comp_kbd_release(c);tick(c,2000000);
}
static void trdos(Computer*c){tap(c,3,4,1);tap(c,1,0,0);tick(c,3000000);printf("TRDOS menu PC=%04x P7=%02x DOS=%d\n",cpu_get_pc(c->cpu),c->p7FFD,c->flgDOS);fflush(stdout);}
/* Tokenized line in the real TR-DOS editing buffer, Enter key executes it.
   No host file-system implementation and no injected disk-service code. */
static void command(Computer*c,const unsigned char*tok,unsigned size,const char*name){
 unsigned e=memRd(c->mem,0x5c59)+256*memRd(c->mem,0x5c5a);
 printf("COMMAND %s E_LINE=%04x\n",name,e);fflush(stdout);
 assert(e>0x5d00&&e+size+2<0x8000);
 for(unsigned j=0;j<size;j++)memWr(c->mem,e+j,tok[j]);
 memWr(c->mem,e+size,13);memWr(c->mem,e+size+1,0x80);
 unsigned addrs[]={0x5c5b,0x5c61,0x5c63,0x5c65};
 for(unsigned j=0;j<4;j++){unsigned n=e+(j==0?size:size+2);memWr(c->mem,addrs[j],n&255);memWr(c->mem,addrs[j]+1,n>>8);}
 armed=1;unsigned old=d_calls;
 comp_kbd_release(c);c->keyb->map[1]&=~1;tick(c,150000);comp_kbd_release(c);tick(c,5000000);
 armed=0;
 printf("DONE %s PC=%04x P7=%02x drive=%02x Dcalls=%u format=%u save=%u load=%u\n",name,cpu_get_pc(c->cpu),c->p7FFD,memRd(c->mem,0x5cf6),d_calls-old,formatted,saved,loaded);fflush(stdout);
}
static void dumpbytes(const unsigned char*p,unsigned n){for(unsigned j=0;j<n;j++)printf("%02x",p[j]);puts("");}
static void screen(Computer*c,const char*name){
 FILE*f=fopen(name,"wb");assert(f);fwrite(c->mem->ramData+5*16384,1,6912,f);fclose(f);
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
 trdos(c);
 const unsigned char format[]={0xd0,'"','D',':','L','A','B','6','0','"'};
 const unsigned char savecmd[]={0xf8,'"','D',':','L','A','B','6','0','"',0xaf,'4','0','9','6','0',',','5','1','2'};
 const unsigned char loadcmd[]={0xef,'"','D',':','L','A','B','6','0','"',0xaf,'4','0','9','6','0'};
 const unsigned char catcmd[]={0xcf,'"','D',':','"'};
 command(c,format,sizeof format,"FORMAT D:LAB60");screen(c,"format.scr");
 unsigned o=offset(8);printf("SERVICE: ");dumpbytes(c->mem->ramData+o+0xe0,32);assert(formatted==1&&c->mem->ramData[o+0xe7]==0x10&&c->mem->ramData[o+0xe3]==0x16);
 for(unsigned i=0;i<512;i++){unsigned v=(i*73+(i/256)*41+0x81)&255;memWr(c->mem,0xa000+i,v);}
 command(c,savecmd,sizeof savecmd,"SAVE D:LAB60 CODE 40960,512");screen(c,"save.scr");
 unsigned dir=offset(0);printf("DIRECTORY: ");dumpbytes(c->mem->ramData+dir,16);
 printf("SERVICE: ");dumpbytes(c->mem->ramData+o+0xe0,32);
 assert(saved==1&&!memcmp(c->mem->ramData+dir,"LAB60   C",9));
 assert(c->mem->ramData[dir+13]==2);
 unsigned de=(c->mem->ramData[dir+15]<<8)|c->mem->ramData[dir+14];
 for(unsigned i=0;i<512;i++){unsigned sec=(de&255)+(i/256),tr=(de>>8)+(sec/16);unsigned pos=offset((tr<<8)|(sec%16));assert(c->mem->ramData[pos+(i%256)]==((i*73+(i/256)*41+0x81)&255));}
 command(c,catcmd,sizeof catcmd,"CAT D:");screen(c,"cat.scr");
 memcpy(save,c->mem->ramData,sizeof save);
 compReset(c,RES_SHADOW);comp_kbd_release(c);tick(c,2000000);
 if(candidate){
  flp_eject(c->dif->fdc->flop[0]);
  for(int j=0;j<3;j++)tap(c,3,4,1);tap(c,1,0,0);assert(mfs_entry);if(attached){assert(ata_reads&&memRd(c->mem,0x8c00)==0xa5);puts("MFS browser reached with HDD");}
  tap(c,5,0,0);assert(mfs_return);tick(c,2000000);
  assert(loadTRD(c,argv[2],0)==ERR_OK);c->dif->fdc->flop[0]->protect=1;
 }
 assert(!memcmp(c->mem->ramData+8*16384,save+8*16384,sizeof save-8*16384));
 trdos(c);
 for(unsigned i=0;i<512;i++)memWr(c->mem,0xa000+i,0);
 command(c,loadcmd,sizeof loadcmd,"LOAD D:LAB60 CODE 40960");screen(c,"load.scr");
 assert(loaded==1);
 for(unsigned i=0;i<512;i++)assert(memRd(c->mem,0xa000+i)==((i*73+(i/256)*41+0x81)&255));
 assert(!memcmp(c->mem->ramData+8*16384,save+8*16384,sizeof save-8*16384));
 assert(!memcmp(c->mem->romData,rom,sizeof rom)&&!guard_reads&&!writes);
 printf("PASS mode=%s FORMAT=%u SAVE=%u LOAD=%u D_ROM_calls=%u RAM8_63_exact=1 FDC_WRITE=%u ATA_attached=%u ATA_READ=%u MFS_entry=%u MFS_return=%u\n",candidate?"candidate":"baseline",formatted,saved,loaded,d_calls,writes,attached,ata_reads,mfs_entry,mfs_return);
 ideCloseFiles(c->ide);
}
