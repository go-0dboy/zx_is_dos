#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
#include <string.h>
#include "spectrum.h"
#include "filetypes/filetypes.h"
#include "cpu/Z80/z80.h"
#include "croc_model.h"
#include "placement.h"
static int hook,load,enter,returned,active,after_return,write_outside,min_sp=0xffff; static unsigned long screen_writes; static unsigned char payload[4096],saved_ram[1048576]; static size_t payload_len; static long outs[65536], reads[65536];static int logcnt,cmdcount,sc_reads,sc_injected,write_count,stage_seen,kernel_diff; static unsigned char expected[25600];
static unsigned char cov[4][16384]; static int poison_hit;
static unsigned char scanner[4096]; static size_t scanner_len;
static int scan_started,scan_finished,scan_total,scan_done_total,loader_total,ram_total;
static unsigned scan_reads,browser_reads;
static unsigned scan_written[3517];
static void result(Computer*c,int addr) {
 printf("SCAN_API ");for(int j=0;j<80;j++)printf("%02x",memRd(c->mem,addr+j));puts("");
}
static int watch_read(Computer*c,int adr,int m1){
 int v=stdMRd(c,adr,m1);MemPage *pg=mem_get_page(c->mem,adr);
 if(pg->type==MEM_ROM){
  unsigned off=(unsigned)((unsigned char*)pg->data-c->mem->romData)+(adr&255);
  if(off<65536){cov[off>>14][off&16383]|=m1?1:2;}
  if(getenv("CHECK_REGION") && off>=0x8600 && off<0x9700){
   int bankoff=off&16383, pc=cpu_get_pc(c->cpu), ok=0;
   if(active && bankoff>=LOADER_START && bankoff<LOADER_END)ok=1;
   if(active && load && !scan_started && !m1 && bankoff>=SCANNER_START && bankoff<SCANNER_START+SCANNER_LEN){scan_reads++;ok=1;}
   if(active && scan_finished && !enter && !m1 && bankoff>=BROWSER_START && bankoff<BROWSER_START+BROWSER_LEN){browser_reads++;ok=1;}
   if(!ok){fprintf(stderr,"UNEXPECTED REGION READ addr=%04x PC=%04x m1=%d\n",bankoff,pc,m1);exit(98);}
  }
 }
 return v;
}
static void cov_save(void){
 FILE*f=fopen("rom-coverage.bin","wb");assert(f);assert(fwrite(cov,1,sizeof cov,f)==sizeof cov);fclose(f);
 for(int b=0;b<4;b++){int op=0,dat=0;for(int j=0;j<16384;j++){op+=!!(cov[b][j]&1);dat+=!!(cov[b][j]&2);}printf("COVERAGE bank=%d opcode=%d data=%d\n",b,op,dat);}
}
static void dump(Computer*c,const char*p){FILE*f=fopen(p,"wb");fprintf(f,"P6\n256 192\n255\n");unsigned char*s=c->mem->ramData+c->vid->vidPage*16384;for(int y=0;y<192;y++)for(int x=0;x<256;x++){int b=s[((y&0xc0)<<5)|((y&7)<<8)|((y&0x38)<<2)|(x>>3)];int a=s[6144+(y>>3)*32+(x>>3)];int col=(b&(128>>(x&7)))?a&7:(a>>3)&7;int v=(a&64)?255:205;unsigned char rgb[3]={(col&2)?v:0,(col&4)?v:0,(col&1)?v:0};fwrite(rgb,1,3,f);}fclose(f);}
static int rd(int a,void*p){return ((unsigned char*)p)[a&16383];}
static void out(Computer*c,int p,int v){outs[p&65535]++;if((p&255)==0xf0 || p==0x1ffd || p==0x7ffd){if((p&255)==0xf0 && getenv("GUARD") && v!=0xec && v!=0x20 && v!=0x21 && v!=0x91 && (v&0xf0)!=0x10){fprintf(stderr,"ATA rejected %02x\n",v);cov_save();exit(99);}if((p&255)==0xf0){cmdcount++; if(v==0x30||v==0x31)write_count++;}if((p&255)==0xf0 || p==0x1ffd || logcnt++<12)printf("OUT %04x %02x PC=%04x DOS=%d CHS=%04x/%02x/%02x\n",p,v,cpu_get_pc(c->cpu),c->flgDOS,c->ide->master->reg.cyl,c->ide->master->reg.head,c->ide->master->reg.sec);}croc_out(c,p,v);}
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
static void tick(Computer*c,long n){for(long i=0;i<n;i++){int pc=cpu_get_pc(c->cpu);
if(getenv("CHECK_REGION")&&pc==0x2885&&!active&&!after_return){hook++;active=1;load=0;enter=0;scan_started=0;scan_finished=0;scan_reads=0;browser_reads=0;memset(scan_written,0,sizeof scan_written);min_sp=0xffff;screen_writes=0;memcpy(saved_ram,c->mem->ramData,sizeof saved_ram);printf("HOOK PC=%04x SP=%04x P7FFD=%02x DOS=%d\n",pc,cpu_get_sp(c->cpu),c->p7FFD,c->flgDOS);}
if(active&&pc==LOADER_START&&!load){assert(!c->flgDOS&&!c->flgROM);load=1;loader_total++;printf("LOADER PC=%04x P7FFD=%02x DOS=%d\n",pc,c->p7FFD,c->flgDOS);}
if(active&&pc==0x4808&&!scan_started){
 scan_started=1;scan_total++;int diff=0;for(int j=0;j<scanner_len;j++){diff+=memRd(c->mem,0x4800+j)!=scanner[j];assert(scan_written[j]==1);}
 printf("SCANNER_BYTES %zu diff=%d reads=%u\n",scanner_len,diff,scan_reads);
 assert(scanner_len==SCANNER_RAM_LEN&&!diff&&scan_reads==SCANNER_LEN);
}
if(active&&scan_started&&!scan_finished&&pc==SCAN_RETURN){
 scan_finished=1;scan_done_total++;result(c,0x5600);
}
if(active&&pc==0x4c20&&scan_finished&&!enter){enter=1;ram_total++;int diff=0;for(int j=0;j<payload_len;j++)diff+=memRd(c->mem,0x4c20+j)!=payload[j];
 printf("LOADED_BYTES %zu diff=%d reads=%u\n",payload_len,diff,browser_reads);
 assert(payload_len==BROWSER_LEN&&!diff&&browser_reads==BROWSER_LEN);printf("RAM PC=%04x P7FFD=%02x DOS=%d\n",pc,c->p7FFD,c->flgDOS);}
if(active&&load){int sp=cpu_get_sp(c->cpu);if(sp<min_sp)min_sp=sp;}
if(pc==0x281c&&active&&enter){returned++;active=0;after_return=1;ramdiff(c,"AT_EXIT");assert(min_sp>=0x5700);printf("WRITE_WATCH outside=%d screen=%lu min_sp=%04x\n",write_outside,screen_writes,min_sp);printf("EXIT PC=%04x SP=%04x P7FFD=%02x DOS=%d\n",pc,cpu_get_sp(c->cpu),c->p7FFD,c->flgDOS);}
if(after_return&&(pc==0x3683||pc==0x3685)){after_return=0;ramdiff(c,"MENU_IDLE");}
if(!stage_seen&&pc==0x613c&&memRd(c->mem,0x613d)==0x10&&memRd(c->mem,0x6000+125)=='K'){stage_seen=1;for(int j=0;j<sizeof(expected);j++)kernel_diff+=memRd(c->mem,0x9c00+j)!=expected[j];printf("BEFORE RST stage2 ROM=%d P7FFD=%02x system_diff=%d\n",c->flgROM,c->p7FFD,kernel_diff);}compExec(c);}}
static void cat(Computer*c){int e=memRd(c->mem,0x5c59)+256*memRd(c->mem,0x5c5a); unsigned char tok[]={0xcf,13,0x80};for(int j=0;j<3;j++)memWr(c->mem,e+j,tok[j]);int addrs[]={0x5c5b,0x5c61,0x5c63,0x5c65};for(int j=0;j<4;j++){int n=e+(j==0?1:3);memWr(c->mem,addrs[j],n&255);memWr(c->mem,addrs[j]+1,n>>8);}c->keyb->map[1]&=~1;tick(c,150000);comp_kbd_release(c);tick(c,25000000);}
static void report(Computer*c,const char*p){printf("%s PC=%04x SP=%04x DOS=%d ROM=%d P7FFD=%02x commands=%d\n",p,cpu_get_pc(c->cpu),cpu_get_sp(c->cpu),c->flgDOS,c->flgROM,c->p7FFD,cmdcount);printf("MARKER %02x PC=%04x HALT=%d ST=%02x\n",memRd(c->mem,0x4c00),cpu_get_pc(c->cpu),c->cpu->flgHALT,c->ide->master->reg.state);dump(c,p);fflush(stdout);}
int main(int argc,char**argv){assert(argc>=6);FILE*sf=fopen(getenv("SCANNER_PAYLOAD"),"rb");assert(sf);scanner_len=fread(scanner,1,sizeof scanner,sf);assert(feof(sf));fclose(sf);FILE*pf=fopen(getenv("MGR_PAYLOAD"),"rb");assert(pf);payload_len=fread(payload,1,sizeof payload,pf);assert(feof(pf));fclose(pf);FILE*ef=fopen(getenv("EXPECTED_KERNEL"),"rb");assert(ef&&fread(expected,1,sizeof expected,ef)==sizeof expected);fclose(ef);Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);HardWare hw=*c->hw;hw.mapMem=croc_map;hw.out=out;hw.in=in;hw.mrd=watch_read;hw.mwr=watch_write;c->hw=&hw;c->reg[510]=0;c->reg[511]=0;vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);c->ide->master->type=IDE_ATA;c->ide->master->hasLBA=1;FILE*f=fopen(getenv("BASE_ROM"),"rb");assert(fread(c->mem->romData,1,524288,f)==524288);fclose(f);unsigned char rom[65536];f=fopen(argv[1],"rb");assert(f); if(getenv("FULL_ROM")){assert(fread(c->mem->romData,1,262144,f)==262144);assert(fgetc(f)==EOF);memcpy(c->mem->romData+262144,c->mem->romData,262144);memcpy(rom,c->mem->romData,65536);}else assert(fread(rom,1,65536,f)==65536);fclose(f);int mask=atoi(argv[2]);for(int i=0;i<4;i++)if(mask&(1<<i))memcpy(c->mem->romData+i*16384,rom+i*16384,16384);
if(getenv("DIS")){int bank=atoi(argv[3]);for(int a=0;a<16384;){char s[128];xMnem m=cpuDisasm(c->cpu,a,s,rd,c->mem->romData+bank*16384);printf("%04x %s\n",a,s);a+=m.len>0?m.len:1;}return 0;}
if(argc>4&&strcmp(argv[4],"none")){ideSetImage(c->ide,IDE_MASTER,argv[4]);assert(c->ide->master->file);fclose(c->ide->master->file);c->ide->master->file=fopen(argv[4],"rb");assert(c->ide->master->file);}compReset(c,atoi(argv[3])?RES_128:RES_SHADOW);if(getenv("FLOPPY"))assert(loadTRD(c,getenv("FLOPPY"),0)==ERR_OK);comp_kbd_release(c);tick(c,2000000);report(c,"start.ppm");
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
char s[64];sprintf(s,"key%02d-%c.ppm",(int)(k-argv[5])+1,*k);report(c,s);}for(int i=0;i<65536;i++)if(outs[i] && ((i&255)==0xf0||i==0x1ffd||i==0x7ffd))printf("PORT %04x count %ld\n",i,outs[i]);printf("STAGE seen=%d diff=%d sector_count_reads=%d injected=%d ATA_WRITES=%d\n",stage_seen,kernel_diff,sc_reads,sc_injected,write_count);
if(getenv("VERIFY")){
 assert(stage_seen && !kernel_diff && c->flgROM && c->p7FFD==0x10 && c->ide->master->reg.state==0x50 && !write_count);
 int sp=cpu_get_sp(c->cpu); const char*name="ide+6   ";for(int j=0;j<8;j++)memWr(c->mem,0x7100+j,name[j]);
 memWr(c->mem,0x7000,0xd7);cpu_set_reg(c->cpu,"A",0xf8);cpu_set_reg(c->cpu,"BC",0x751);cpu_set_reg(c->cpu,"HL",0x7100);cpu_set_pc(c->cpu,0x7000);
 long n=0;while(cpu_get_pc(c->cpu)!=0x7001&&n<1000000){compExec(c);n++;}assert(n<1000000 && !(cpu_get_flag(c->cpu)&1) && cpu_get_sp(c->cpu)==sp);int ch=cpu_get_reg(c->cpu,"HL'",NULL);printf("ide+6 channel=%04x len=%d\n",ch,memRd(c->mem,ch+6)+256*memRd(c->mem,ch+7));assert(memRd(c->mem,ch+6)+256*memRd(c->mem,ch+7)==1629);
 for(int j=0;j<3;j++){cpu_set_reg(c->cpu,"A","SQT"[j]);cpu_set_reg(c->cpu,"BC",0x4a);cpu_set_pc(c->cpu,0x7000);n=0;while(cpu_get_pc(c->cpu)!=0x7001&&n<1000000){compExec(c);n++;}assert(n<1000000&&!(cpu_get_flag(c->cpu)&1));printf("%c maps to %d\n","SQT"[j],cpu_get_reg(c->cpu,"A",NULL));assert(cpu_get_reg(c->cpu,"A",NULL)==2);}
 const char *cmd="C:UTIL\\dev.com\r";for(int j=0;j<strlen(cmd);j++)memWr(c->mem,0x7100+j,cmd[j]);cpu_set_reg(c->cpu,"A",0);cpu_set_reg(c->cpu,"BC",0x48);cpu_set_reg(c->cpu,"HL",0x7100);cpu_set_pc(c->cpu,0x7000);n=0;while(cpu_get_pc(c->cpu)!=0x7001&&n<1000000){compExec(c);n++;}printf("DEV execution steps=%ld PC=%04x A=%02x F=%02x\n",n,cpu_get_pc(c->cpu),cpu_get_reg(c->cpu,"A",NULL),cpu_get_flag(c->cpu));report(c,"dev.ppm");
}
printf("HOOK_TRACE hook=%d loader=%d scanner=%d scan_return=%d ram=%d returned=%d\n",hook,loader_total,scan_total,scan_done_total,ram_total,returned);assert(hook==loader_total&&hook==scan_total&&hook==scan_done_total&&hook==ram_total);cov_save();ideCloseFiles(c->ide);return 0;}

