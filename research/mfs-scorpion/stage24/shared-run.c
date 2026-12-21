#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
#include <string.h>
#include "spectrum.h"
#include "filetypes/filetypes.h"
#include "cpu/Z80/z80.h"
#include "croc_model.h"
#include "shared-placement.h"
#ifndef BROWSER_FIRST_LEN
#define BROWSER_FIRST_LEN BROWSER_LEN
#define BROWSER2_START 0
#define BROWSER2_LEN 0
#define REGION2_START 0
#define REGION2_END 0
#endif
static int hook,load,enter,returned,active,after_return,write_outside,min_sp=0xffff; static unsigned long screen_writes; static unsigned char payload[4096],saved_ram[1048576]; static size_t payload_len; static long outs[65536], reads[65536];static int logcnt,cmdcount,sc_reads,sc_injected,write_count,stage_seen,kernel_diff; static unsigned char expected[25600];
static unsigned char cov[4][16384]; static int poison_hit;
static unsigned char scanner[4096]; static size_t scanner_len;
static int scan_started,scan_finished,scan_total,scan_done_total,loader_total,ram_total;
static unsigned scan_reads,browser_reads,common_reads; static unsigned char common_payload[512];static size_t common_len;
static unsigned scan_written[3517];
static unsigned long legacy_reads, legacy_m1, legacy_addr[16384], vector_hits[6], bridge_hits[2], region_m1[16384];
static unsigned long bridge_match[2],bridge_other[2];static unsigned long fdc_writes,fdc_reads,fdc_cmds;static int vector_ay;static int vector_ay_count;
static int previous_m1=-1, trace_once=0;
static const int vectors[]={0x11b,0x11e,0x121,0x124,0x127,0x12a};
static void result(Computer*c,int addr) {
 printf("SCAN_API ");for(int j=0;j<80;j++)printf("%02x",memRd(c->mem,addr+j));puts("");
}
static int watch_read(Computer*c,int adr,int m1){
 int v=stdMRd(c,adr,m1);MemPage *pg=mem_get_page(c->mem,adr);
 if(pg->type==MEM_ROM){
  unsigned off=(unsigned)((unsigned char*)pg->data-c->mem->romData)+(adr&255);
  if(off<65536){cov[off>>14][off&16383]|=m1?1:2;}
  if(off>=0x8000&&off<0xc000){
   int a=off-0x8000;
   if(m1)for(int j=0;j<6;j++)if(a==vectors[j])vector_hits[j]++;
   if(!active&&a>=0x600&&a<0x1700){
    legacy_reads++;legacy_m1+=!!m1;legacy_addr[a]++;
    if(m1)region_m1[a]++;
    if(!trace_once){printf("FIRST_LEGACY_READ offset=%04x pc=%04x m1=%d prev_phys_m1=%06x\n",a,cpu_get_pc(c->cpu),m1,previous_m1);fflush(stdout);trace_once=1;}
   }
  }
  if(m1)previous_m1=off;
  if(getenv("CHECK_REGION") && ((off>=0x8000+REGION_START && off<0x8000+REGION_END)||(off>=0x8000+REGION2_START && off<0x8000+REGION2_END))){
   int bankoff=off&16383, pc=cpu_get_pc(c->cpu), ok=0;
   if(active && bankoff>=LOADER_START && bankoff<LOADER_END)ok=1;
   if(active && load && !scan_started && !m1 && bankoff>=COMMON_START && bankoff<COMMON_START+COMMON_LEN){common_reads++;ok=1;}
   if(active && load && !scan_started && !m1 && bankoff>=SCANNER_START && bankoff<SCANNER_START+SCANNER_LEN){scan_reads++;ok=1;}
   if(active && scan_finished && !enter && !m1 && ((bankoff>=BROWSER_START && bankoff<BROWSER_START+BROWSER_FIRST_LEN)||(bankoff>=BROWSER2_START && bankoff<BROWSER2_START+BROWSER2_LEN))){browser_reads++;ok=1;}
   if(!ok){fprintf(stderr,"UNEXPECTED REGION READ addr=%04x PC=%04x m1=%d\n",bankoff,pc,m1);exit(98);}
  }
 }else if(m1&&pg->type==MEM_RAM){
  unsigned off=(unsigned)((unsigned char*)pg->data-c->mem->ramData)+(adr&255);
  for(int j=0;j<2;j++){
   const int aa=j?0x5b34:0x5b2f;const unsigned char sig[2][8]={{0x21,0xd8,0x06,0x18,0x03,0x21,0xca,0x07},{0x21,0xca,0x07,0x08,0x01,0xfd,0x7f,0x3a}};
   if(off==5*16384+(aa-0x4000)){
    bridge_hits[j]++;int match=!memcmp(c->mem->ramData+off,sig[j],8);
    unsigned long *count=match?&bridge_match[j]:&bridge_other[j];
    if(!(*count)++){printf("BRIDGE_EXEC addr=%04x signature=%s bytes=",aa,match?"ROM2":"OTHER");for(int k=0;k<8;k++)printf("%02x",c->mem->ramData[off+k]);printf(" PC=%04x DOS=%d ROM=%d P7=%02x prev=%06x\n",cpu_get_pc(c->cpu),c->flgDOS,c->flgROM,c->p7FFD,previous_m1);}
   }
  }
  previous_m1=0x100000+off;
 }
 return v;
}
static void cov_save(void){
 FILE*f=fopen("rom-coverage.bin","wb");assert(f);assert(fwrite(cov,1,sizeof cov,f)==sizeof cov);fclose(f);
 printf("LEGACY_READS %lu M1 %lu\n",legacy_reads,legacy_m1);
 for(int j=0;j<6;j++)printf("VECTOR %04x count=%lu\n",vectors[j],vector_hits[j]);
 printf("RAM_BRIDGE 5b2f=%lu 5b34=%lu\n",bridge_hits[0],bridge_hits[1]);printf("BRIDGE_SIGNATURE ROM2=%lu,%lu OTHER=%lu,%lu\n",bridge_match[0],bridge_match[1],bridge_other[0],bridge_other[1]);
 for(int j=0x600;j<0x1700;j++)if(legacy_addr[j])printf("LEGACY_BYTE %04x reads=%lu m1=%lu\n",j,legacy_addr[j],region_m1[j]);
 printf("FDC_COMMANDS=%lu READ=%lu WRITE=%lu\n",fdc_cmds,fdc_reads,fdc_writes);
 for(int b=0;b<4;b++){int op=0,dat=0;for(int j=0;j<16384;j++){op+=!!(cov[b][j]&1);dat+=!!(cov[b][j]&2);}printf("COVERAGE bank=%d opcode=%d data=%d\n",b,op,dat);}
}
static void dump(Computer*c,const char*p){FILE*f=fopen(p,"wb");fprintf(f,"P6\n256 192\n255\n");unsigned char*s=c->mem->ramData+c->vid->vidPage*16384;for(int y=0;y<192;y++)for(int x=0;x<256;x++){int b=s[((y&0xc0)<<5)|((y&7)<<8)|((y&0x38)<<2)|(x>>3)];int a=s[6144+(y>>3)*32+(x>>3)];int col=(b&(128>>(x&7)))?a&7:(a>>3)&7;int v=(a&64)?255:205;unsigned char rgb[3]={(col&2)?v:0,(col&4)?v:0,(col&1)?v:0};fwrite(rgb,1,3,f);}fclose(f);}
static int rd(int a,void*p){return ((unsigned char*)p)[a&16383];}
static void out(Computer*c,int p,int v){
 if(vector_ay&&(p==0xfffd||p==0xbffd)){printf("VECTOR11E_PORT %04x %02x\n",p,v);vector_ay_count++;}

 if(c->flgBDI&&(p&255)==0x1f){fdc_cmds++;if((v&0xe0)==0x80)fdc_reads++;if((v&0xe0)==0xa0||(v&0xf0)==0xf0){fdc_writes++;fprintf(stderr,"FDC WRITE BLOCKED %02x\n",v);exit(91);}}
 outs[p&65535]++;if((p&255)==0xf0 || p==0x1ffd || p==0x7ffd){if((p&255)==0xf0 && getenv("GUARD") && v!=0xec && v!=0x20 && v!=0x21 && v!=0x91 && (v&0xf0)!=0x10){fprintf(stderr,"ATA rejected %02x\n",v);cov_save();exit(99);}if((p&255)==0xf0){cmdcount++; if(v==0x30||v==0x31)write_count++;}if((p&255)==0xf0 || p==0x1ffd || logcnt++<12)printf("OUT %04x %02x PC=%04x DOS=%d CHS=%04x/%02x/%02x\n",p,v,cpu_get_pc(c->cpu),c->flgDOS,c->ide->master->reg.cyl,c->ide->master->reg.head,c->ide->master->reg.sec);}croc_out(c,p,v);}
static int in(Computer*c,int p){reads[p&65535]++;int v=croc_in(c,p);int pc=cpu_get_pc(c->cpu);if((p&255)==0x50 && pc>=0x5e00 && pc<0x6000){sc_reads++; if(getenv("EARLY_COUNT")){sc_injected++;return 0;}}return v;}
static void watch_write(Computer*c,int addr,int val) {
 if(active) {
  if(!scan_started && addr>=0x4800 && addr<0x4800+SCANNER_RAM_LEN)scan_written[addr-0x4800]++;
  if(addr<0x4000||addr>=0x5b00) {write_outside++;fprintf(stderr,"OUTSIDE SCREEN WRITE addr=%04x PC=%04x\n",addr,cpu_get_pc(c->cpu));exit(97);}
  screen_writes++;
 }
 stdMWr(c,addr,val);
}
static void ramdiff(Computer*c,const char *label) {
 size_t diffs[64]={0},outside=0,screen=0;
 for(size_t j=0;j<sizeof saved_ram;j++)if(saved_ram[j]!=c->mem->ramData[j]) {
  diffs[j/16384]++;
  if(j>=5*16384 && j<5*16384+6912)screen++;else outside++;
 }
 printf("%s BANK2_RAM_DIFF=%zu SCREEN_DIFF=%zu NON_SCREEN_DIFF=%zu",label,diffs[2],screen,outside);
 for(int j=0;j<64;j++)if(diffs[j])printf(" BANK%d=%zu",j,diffs[j]);
 puts("");
 if(!strcmp(label,"AT_EXIT"))assert(!outside);
}
static int rom2_pc(Computer*c,int a){MemPage*pg=mem_get_page(c->mem,a);return pg->type==MEM_ROM&&((unsigned char*)pg->data-c->mem->romData)+(a&255)==0x8000+a;}
static void tick(Computer*c,long n){for(long i=0;i<n;i++){int pc=cpu_get_pc(c->cpu);
if(getenv("CHECK_REGION")&&pc==0x2885&&rom2_pc(c,pc)&&!active&&!after_return){hook++;active=1;load=0;enter=0;scan_started=0;scan_finished=0;scan_reads=0;browser_reads=0;common_reads=0;memset(scan_written,0,sizeof scan_written);min_sp=0xffff;screen_writes=0;memcpy(saved_ram,c->mem->ramData,sizeof saved_ram);printf("HOOK PC=%04x SP=%04x P7FFD=%02x DOS=%d\n",pc,cpu_get_sp(c->cpu),c->p7FFD,c->flgDOS);}
if(active&&pc==LOADER_START&&!load){assert(!c->flgDOS&&!c->flgROM);load=1;loader_total++;printf("LOADER PC=%04x P7FFD=%02x DOS=%d\n",pc,c->p7FFD,c->flgDOS);}
if(active&&pc==0x4808&&!scan_started){
 scan_started=1;scan_total++;int cdiff=0;for(int j=0;j<common_len;j++)cdiff+=memRd(c->mem,0x5400+j)!=common_payload[j];printf("COMMON_BYTES %zu diff=%d reads=%u\n",common_len,cdiff,common_reads);assert(common_len==COMMON_RAM_LEN&&!cdiff&&common_reads==COMMON_LEN);int diff=0;for(int j=0;j<scanner_len;j++){diff+=memRd(c->mem,0x4800+j)!=scanner[j];assert(scan_written[j]==1);}
 printf("SCANNER_BYTES %zu diff=%d reads=%u\n",scanner_len,diff,scan_reads);
 assert(scanner_len==SCANNER_RAM_LEN&&!diff&&scan_reads==SCANNER_LEN);
}
if(active&&scan_started&&!scan_finished&&pc==SCAN_RETURN){
 scan_finished=1;scan_done_total++;result(c,0x5600);
}
if(active&&pc==0x4c20&&scan_finished&&!enter){enter=1;ram_total++;int diff=0;for(int j=0;j<payload_len;j++)diff+=memRd(c->mem,0x4c20+j)!=payload[j];
 printf("LOADED_BYTES %zu diff=%d reads=%u\n",payload_len,diff,browser_reads);
 assert(payload_len==BROWSER_RAM_LEN&&!diff&&browser_reads==BROWSER_LEN);printf("RAM PC=%04x P7FFD=%02x DOS=%d\n",pc,c->p7FFD,c->flgDOS);}
if(active&&load){int sp=cpu_get_sp(c->cpu);if(sp<min_sp)min_sp=sp;}
if(pc==0x281c&&rom2_pc(c,pc)&&active&&enter){returned++;active=0;after_return=1;ramdiff(c,"AT_EXIT");assert(min_sp>=0x5700);printf("WRITE_WATCH outside=%d screen=%lu min_sp=%04x\n",write_outside,screen_writes,min_sp);printf("EXIT PC=%04x SP=%04x P7FFD=%02x DOS=%d\n",pc,cpu_get_sp(c->cpu),c->p7FFD,c->flgDOS);}
if(after_return&&(pc==0x3683||pc==0x3685)){after_return=0;ramdiff(c,"MENU_IDLE");}
if(!stage_seen&&pc==0x613c&&memRd(c->mem,0x613d)==0x10&&memRd(c->mem,0x6000+125)=='K'){stage_seen=1;for(int j=0;j<sizeof(expected);j++)kernel_diff+=memRd(c->mem,0x9c00+j)!=expected[j];printf("BEFORE RST stage2 ROM=%d P7FFD=%02x system_diff=%d\n",c->flgROM,c->p7FFD,kernel_diff);}compExec(c);}}
static void cat(Computer*c){int e=memRd(c->mem,0x5c59)+256*memRd(c->mem,0x5c5a); unsigned char tok[]={0xcf,13,0x80};for(int j=0;j<3;j++)memWr(c->mem,e+j,tok[j]);int addrs[]={0x5c5b,0x5c61,0x5c63,0x5c65};for(int j=0;j<4;j++){int n=e+(j==0?1:3);memWr(c->mem,addrs[j],n&255);memWr(c->mem,addrs[j]+1,n>>8);}c->keyb->map[1]&=~1;tick(c,150000);comp_kbd_release(c);tick(c,25000000);}
static int w16(Computer*c,int a){return memRd(c->mem,a)+256*memRd(c->mem,a+1);}
static void put16(Computer*c,int a,int v){memWr(c->mem,a,v&255);memWr(c->mem,a+1,v>>8);}
static void enter_line(Computer*c,const unsigned char*t,int n){
 int e=w16(c,0x5c59);assert(e>=0x5ccb&&e<0xfa00&&n<100);
 printf("EDIT e=%04x len=%d line=",e,n);for(int j=0;j<n;j++)printf("%02x",t[j]);puts("");
 for(int j=0;j<n;j++)memWr(c->mem,e+j,t[j]);
 memWr(c->mem,e+n,13);memWr(c->mem,e+n+1,0x80);
 put16(c,0x5c5b,e+n);put16(c,0x5c61,e+n+2);put16(c,0x5c63,e+n+2);put16(c,0x5c65,e+n+2);
 c->keyb->map[1]&=~1;tick(c,150000);comp_kbd_release(c);tick(c,2000000);
}
static void screen_raw(Computer*c,const char*p){FILE*f=fopen(p,"wb");assert(f);assert(fwrite(c->mem->ramData+c->vid->vidPage*16384,1,6912,f)==6912);fclose(f);}
static void basic_suite(Computer*c){
 const char *path=getenv("BASIC_LINES");assert(path);FILE*f=fopen(path,"rb");assert(f);int n,k=0;
 while((n=fgetc(f))!=EOF){unsigned char line[100];assert(n>0&&n<100&&fread(line,1,n,f)==n);enter_line(c,line,n);
 char p[64];sprintf(p,"basic%02d.scr",++k);screen_raw(c,p);printf("BASIC_DONE %d PC=%04x SP=%04x P7=%02x DOS=%d ERR=%02x\n",k,cpu_get_pc(c->cpu),cpu_get_sp(c->cpu),c->p7FFD,c->flgDOS,memRd(c->mem,0x5c3a));dump(c,strcat(strcpy((char[64]){0},p),".ppm"));fflush(stdout);}
 fclose(f);
}
static void bios_api(Computer*c,int drive,int track,int sector,int count,int op){
 unsigned char code[]={0xf3,0x31,0xf0,0xbf,0x3e,drive,0x01,op,count,0x11,sector,track,0x21,0,0xa0,0xcd,0x13,0x3d,0x76};
 for(int j=0;j<sizeof code;j++)memWr(c->mem,0x9000+j,code[j]);
 c->cpu->flgHALT=0;cpu_set_pc(c->cpu,0x9000);
 long n=0;while(cpu_get_pc(c->cpu)!=0x9012&&n<30000000){tick(c,1);n++;}
 printf("BIOS drive=%d op=%d track=%d sector=%d count=%d steps=%ld PC=%04x SP=%04x BC=%04x selected=%02x\n",drive,op,track,sector,count,n,cpu_get_pc(c->cpu),cpu_get_sp(c->cpu),cpu_get_reg(c->cpu,"BC",NULL),memRd(c->mem,0x5cf6));fflush(stdout);
 assert(n<30000000);assert((cpu_get_reg(c->cpu,"BC",NULL)&255)==0);assert(memRd(c->mem,0x5cf6)==drive);
}
static void disk_suite(Computer*c){
 unsigned char saved[256],pattern[256],neighbor[256];
 // Physical D selection is confirmed via the native drive variable for each call.
 bios_api(c,3,0,0,0,1);
 bios_api(c,3,1,1,1,5);for(int j=0;j<256;j++)neighbor[j]=memRd(c->mem,0xa000+j);
 bios_api(c,3,1,0,1,5);for(int j=0;j<256;j++){saved[j]=memRd(c->mem,0xa000+j);pattern[j]=saved[j]^((j*67+41)&255);}
 for(int j=0;j<256;j++)memWr(c->mem,0xa000+j,pattern[j]);
 bios_api(c,3,1,0,1,6);
 for(int j=0;j<256;j++)memWr(c->mem,0xa000+j,0x5a);
 bios_api(c,3,1,0,1,5);
 int diff=0;for(int j=0;j<256;j++)diff+=memRd(c->mem,0xa000+j)!=pattern[j];
 printf("RAMDISK D READBACK diff=%d\n",diff);assert(!diff);
 for(int j=0;j<256;j++)memWr(c->mem,0xa000+j,saved[j]);
 bios_api(c,3,1,0,1,6);
 for(int j=0;j<256;j++)memWr(c->mem,0xa000+j,0x5a);
 bios_api(c,3,1,0,1,5);diff=0;for(int j=0;j<256;j++)diff+=memRd(c->mem,0xa000+j)!=saved[j];
 printf("RAMDISK D RESTORE diff=%d\n",diff);assert(!diff);
 bios_api(c,3,1,1,1,5);diff=0;for(int j=0;j<256;j++)diff+=memRd(c->mem,0xa000+j)!=neighbor[j];
 printf("RAMDISK D NEIGHBOR diff=%d\n",diff);assert(!diff);
 FILE*o=fopen("ramdisk-evidence.bin","wb");assert(o);assert(fwrite(saved,1,256,o)==256&&fwrite(pattern,1,256,o)==256&&fwrite(neighbor,1,256,o)==256);fclose(o);
 if(getenv("FLOPPY")){
  FILE*f=fopen(getenv("FLOPPY"),"rb");assert(f);
  for(int t=0;t<2;t++){
   unsigned char want[4096];assert(fread(want,1,4096,f)==4096);
   bios_api(c,0,0,0,0,1);bios_api(c,0,t,0,16,5);
   int d=0;for(int j=0;j<4096;j++)d+=memRd(c->mem,0xa000+j)!=want[j];
   printf("FDD A TRACK %d diff=%d\n",t,d);assert(!d);
  }fclose(f);
 }
}
static void bridge_suite(Computer*c){
 assert(!c->flgDOS&&!c->flgROM&&c->p7FFD==7);
 // Exercise the short, no-peripheral branches of two actual vectors. No hardware RS232 claim.
 unsigned char code[]={0xf3,0x31,0xf0,0xbf,0xcd,0x21,0x01,0x76};
 for(int j=0;j<sizeof code;j++)memWr(c->mem,0x9000+j,code[j]);
 memWr(c->mem,0x5b61,1);memWr(c->mem,0x5b62,0x41);
 c->cpu->flgHALT=0;cpu_set_pc(c->cpu,0x9000);
 int n=0;while(cpu_get_pc(c->cpu)!=0x9007&&n<100000){tick(c,1);n++;}
 assert(n<100000&&cpu_get_reg(c->cpu,"A",NULL)==0x41&&(cpu_get_flag(c->cpu)&1)&&memRd(c->mem,0x5b61)==0);
 printf("VECTOR121 A=41 carry=1 latch=0 steps=%d\n",n);
 code[5]=0x24;for(int j=0;j<sizeof code;j++)memWr(c->mem,0x9000+j,code[j]);
 memWr(c->mem,0x5b65,2);cpu_set_reg(c->cpu,"A",0x42);
 c->cpu->flgHALT=0;cpu_set_pc(c->cpu,0x9000);n=0;while(cpu_get_pc(c->cpu)!=0x9007&&n<100000){tick(c,1);n++;}
 assert(n<100000&&memRd(c->mem,0x5b65)==1&&memRd(c->mem,0x5c0f)==0x42);
 printf("VECTOR124 A=42 counter=1 char=42 steps=%d\n",n);
 if(getenv("VECTOR_11E")){
  code[5]=0x1e;
  for(int j=0;j<sizeof code;j++)memWr(c->mem,0x9000+j,code[j]);
  cpu_set_reg(c->cpu,"A",0xa5);c->cpu->flgHALT=0;cpu_set_pc(c->cpu,0x9000);n=0;vector_ay=1;
  while(cpu_get_pc(c->cpu)!=0x9007&&n<100000){tick(c,1);n++;}
  vector_ay=0;assert(n<100000&&vector_ay_count==11);printf("VECTOR11E DONE steps=%d ports=%d\n",n,vector_ay_count);
 }

}
static void report(Computer*c,const char*p){printf("%s PC=%04x SP=%04x DOS=%d ROM=%d P7FFD=%02x commands=%d\n",p,cpu_get_pc(c->cpu),cpu_get_sp(c->cpu),c->flgDOS,c->flgROM,c->p7FFD,cmdcount);printf("MARKER %02x PC=%04x HALT=%d ST=%02x\n",memRd(c->mem,0x4c00),cpu_get_pc(c->cpu),c->cpu->flgHALT,c->ide->master->reg.state);dump(c,p);fflush(stdout);}
int main(int argc,char**argv){assert(argc>=6);FILE*cf=fopen(getenv("COMMON_PAYLOAD"),"rb");assert(cf);common_len=fread(common_payload,1,sizeof common_payload,cf);assert(feof(cf));fclose(cf);FILE*sf=fopen(getenv("SCANNER_PAYLOAD"),"rb");assert(sf);scanner_len=fread(scanner,1,sizeof scanner,sf);assert(feof(sf));fclose(sf);FILE*pf=fopen(getenv("MGR_PAYLOAD"),"rb");assert(pf);payload_len=fread(payload,1,sizeof payload,pf);assert(feof(pf));fclose(pf);FILE*ef=fopen(getenv("EXPECTED_KERNEL"),"rb");assert(ef&&fread(expected,1,sizeof expected,ef)==sizeof expected);fclose(ef);Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);HardWare hw=*c->hw;hw.mapMem=croc_map;hw.out=out;hw.in=in;hw.mrd=watch_read;hw.mwr=watch_write;c->hw=&hw;c->reg[510]=0;c->reg[511]=0;vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);c->ide->master->type=IDE_ATA;c->ide->master->hasLBA=1;FILE*f=fopen(getenv("BASE_ROM"),"rb");assert(fread(c->mem->romData,1,524288,f)==524288);fclose(f);unsigned char rom[65536];f=fopen(argv[1],"rb");assert(f); if(getenv("FULL_ROM")){assert(fread(c->mem->romData,1,262144,f)==262144);assert(fgetc(f)==EOF);memcpy(c->mem->romData+262144,c->mem->romData,262144);memcpy(rom,c->mem->romData,65536);}else assert(fread(rom,1,65536,f)==65536);fclose(f);int mask=atoi(argv[2]);for(int i=0;i<4;i++)if(mask&(1<<i))memcpy(c->mem->romData+i*16384,rom+i*16384,16384);
if(getenv("DIS")){int bank=atoi(argv[3]);for(int a=0;a<16384;){char s[128];xMnem m=cpuDisasm(c->cpu,a,s,rd,c->mem->romData+bank*16384);printf("%04x %s\n",a,s);a+=m.len>0?m.len:1;}return 0;}
if(argc>4&&strcmp(argv[4],"none")){ideSetImage(c->ide,IDE_MASTER,argv[4]);assert(c->ide->master->file);fclose(c->ide->master->file);c->ide->master->file=fopen(argv[4],"rb");assert(c->ide->master->file);}compReset(c,atoi(argv[3])?RES_128:RES_SHADOW);if(getenv("FLOPPY")){assert(loadTRD(c,getenv("FLOPPY"),0)==ERR_OK);c->dif->fdc->flop[0]->protect=1;}comp_kbd_release(c);tick(c,2000000);report(c,"start.ppm");
if(getenv("SCAN_REFERENCE")){
 FILE*f=fopen(getenv("SCAN_REFERENCE"),"rb");assert(f);int k=0,b;while((b=fgetc(f))!=EOF){assert(k<4096);memWr(c->mem,0x8000+k++,b);}fclose(f);
 assert(k==SCANNER_RAM_LEN);c->cpu->flgHALT=0;cpu_set_pc(c->cpu,0x8000);
 long n=0;while(n<100000000&&!c->cpu->flgHALT){compExec(c);n++;}assert(n<100000000);
 result(c,0x9000);printf("REFERENCE steps=%ld ATA_WRITES=%d\n",n,write_count);cov_save();ideCloseFiles(c->ide);return 0;
}
if(argc>5)for(char*k=argv[5];*k;k++){int old_return=returned;if(*k=='x'){cat(c);report(c,"cat.ppm");continue;}if(*k=='>'){c->keyb->map[7]&=~1;c->keyb->map[3]&=~4;}if(*k=='d'){c->keyb->map[7]&=~1;c->keyb->map[3]&=~16;}if(*k=='u'){c->keyb->map[7]&=~1;c->keyb->map[3]&=~8;}if(*k=='e')c->keyb->map[1]&=~1;if(*k=='6')c->keyb->map[3]&=~16;if(*k=='7')c->keyb->map[3]&=~8;if(*k=='q')c->keyb->map[5]&=~1;
if(*k=='n')c->keyb->map[0]&=~8;
if(*k=='r')c->keyb->map[5]&=~8;
if(*k=='p')c->keyb->map[2]&=~1;
if(*k=='1')c->keyb->map[4]&=~1;
if(*k=='4')c->keyb->map[4]&=~8;
if(*k=='0')c->keyb->map[3]&=~1;
if(*k=='3')c->keyb->map[4]&=~4;
if(*k=='2')c->keyb->map[4]&=~2;if(*k=='c')c->keyb->map[7]&=~8;if(*k=='a')c->keyb->map[6]&=~1;if(*k=='t')c->keyb->map[5]&=~16;tick(c,100000);comp_kbd_release(c);tick(c,2000000);if(*k=='e'&&getenv("FLOPPY"))tick(c,8000000);
if(getenv("SYNC_MENU")&&returned>old_return){int j=0;while(j<4000000&&(cpu_get_pc(c->cpu)!=0x3683||c->flgDOS||c->flgROM||c->p7FFD!=7)){tick(c,1);j++;}assert(j<4000000);printf("MENU_SYNC waited=%d PC=%04x\n",j,cpu_get_pc(c->cpu));}
char s[64];sprintf(s,"key%02d-%c.ppm",(int)(k-argv[5])+1,*k);report(c,s);}if(getenv("BASIC_LINES"))basic_suite(c);if(getenv("RAMDISK_TEST"))disk_suite(c);if(getenv("VECTOR_TEST"))bridge_suite(c);for(int i=0;i<65536;i++)if(outs[i] && ((i&255)==0xf0||i==0x1ffd||i==0x7ffd))printf("PORT %04x count %ld\n",i,outs[i]);printf("STAGE seen=%d diff=%d sector_count_reads=%d injected=%d ATA_WRITES=%d\n",stage_seen,kernel_diff,sc_reads,sc_injected,write_count);
if(getenv("VERIFY")){
 assert(stage_seen && !kernel_diff && c->flgROM && c->p7FFD==0x10 && c->ide->master->reg.state==0x50 && !write_count);
 int sp=cpu_get_sp(c->cpu); const char*name="ide+6   ";for(int j=0;j<8;j++)memWr(c->mem,0x7100+j,name[j]);
 memWr(c->mem,0x7000,0xd7);cpu_set_reg(c->cpu,"A",0xf8);cpu_set_reg(c->cpu,"BC",0x751);cpu_set_reg(c->cpu,"HL",0x7100);cpu_set_pc(c->cpu,0x7000);
 long n=0;while(cpu_get_pc(c->cpu)!=0x7001&&n<1000000){compExec(c);n++;}assert(n<1000000 && !(cpu_get_flag(c->cpu)&1) && cpu_get_sp(c->cpu)==sp);int ch=cpu_get_reg(c->cpu,"HL'",NULL);printf("ide+6 channel=%04x len=%d\n",ch,memRd(c->mem,ch+6)+256*memRd(c->mem,ch+7));assert(memRd(c->mem,ch+6)+256*memRd(c->mem,ch+7)==1629);
 for(int j=0;j<3;j++){cpu_set_reg(c->cpu,"A","SQT"[j]);cpu_set_reg(c->cpu,"BC",0x4a);cpu_set_pc(c->cpu,0x7000);n=0;while(cpu_get_pc(c->cpu)!=0x7001&&n<1000000){compExec(c);n++;}assert(n<1000000&&!(cpu_get_flag(c->cpu)&1));printf("%c maps to %d\n","SQT"[j],cpu_get_reg(c->cpu,"A",NULL));assert(cpu_get_reg(c->cpu,"A",NULL)==2);}
 const char *cmd="C:UTIL\\dev.com\r";for(int j=0;j<strlen(cmd);j++)memWr(c->mem,0x7100+j,cmd[j]);cpu_set_reg(c->cpu,"A",0);cpu_set_reg(c->cpu,"BC",0x48);cpu_set_reg(c->cpu,"HL",0x7100);cpu_set_pc(c->cpu,0x7000);n=0;while(cpu_get_pc(c->cpu)!=0x7001&&n<1000000){compExec(c);n++;}printf("DEV execution steps=%ld PC=%04x A=%02x F=%02x\n",n,cpu_get_pc(c->cpu),cpu_get_reg(c->cpu,"A",NULL),cpu_get_flag(c->cpu));report(c,"dev.ppm");
}
printf("HOOK_TRACE hook=%d loader=%d scanner=%d scan_return=%d ram=%d returned=%d\n",hook,loader_total,scan_total,scan_done_total,ram_total,returned);assert(hook==loader_total&&hook==scan_total&&hook==scan_done_total&&hook==ram_total);cov_save();ideCloseFiles(c->ide);return 0;}

