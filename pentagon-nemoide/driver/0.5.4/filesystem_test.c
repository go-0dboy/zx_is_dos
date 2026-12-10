#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
#include "spectrum.h"
#include "cpu/Z80/z80.h"
#include "filetypes/filetypes.h"
#include "croc_model.h"
#include "symbols.h"
/* Optional fault injection: corrupt one original-driver data read, then
 * report DRQ on subsequent non-driver status reads. Not a hardware model. */
static int injected, early_count, nodrq_reads, write_commands, write_injected;
static void probe_out(Computer*c,int port,int val){
 int write=(port&255)==0xf0 && (val==0x30||val==0x31);
 if(write)write_commands++;
 croc_out(c,port,val);
 if(write && write_commands==2 && getenv("WRITE_ABRT")){
    c->ide->master->reg.state=0x51;c->ide->master->reg.err=4;c->ide->master->buf.mode=HDB_IDLE;write_injected=1;
 }
}
static int probe_in(Computer*c,int port){
 int v=croc_in(c,port),pc=cpu_get_pc(c->cpu);
 if(getenv("WRITE_STALL") && write_commands==2 && (port&255)==0xf0 && pc>=SYM_WAITDRQ && pc<SYM_WAITEND){write_injected=1;nodrq_reads++;return 0x50;}
 if(getenv("PROBE_NO_DRQ") && pc>=0xb1d7 && pc<=0xb1d9 && (port&255)==0xf0){nodrq_reads++;return 0x50;}
 if(getenv("PROBE_EARLY_COUNT") && pc>=0xb1b7 && pc<=0xb1b9 && (port&255)==0x50 && v!=0){early_count++; printf("inject early count at PC=%04x raw=%02x\n",pc,v);return 0;}
 if(getenv("PROBE_FAULT")){
  if(!injected && pc>=0xb000 && pc<0xb3e8 && (port&255)==0x10){injected=1;return v^1;}
  if(injected && pc>=0x8000 && pc<0xb000 && (port&255)==0xf0)return v|8;
 }
 return v;
}
static int wr(Computer*c,int a,const unsigned char*b,int n){for(int i=0;i<n;i++)memWr(c->mem,a+i,b[i]);return n;}
static void dump(Computer*c,const char*p){FILE*f=fopen(p,"wb");fprintf(f,"P6\n256 192\n255\n");unsigned char *s=c->mem->ramData+c->vid->vidPage*16384;for(int y=0;y<192;y++)for(int x=0;x<256;x++){int b=s[((y&0xc0)<<5)|((y&7)<<8)|((y&0x38)<<2)|(x>>3)];int a=s[6144+(y>>3)*32+(x>>3)];int col=(b&(128>>(x&7)))?a&7:(a>>3)&7;int v=(a&64)?255:205;unsigned char rgb[3]={(col&2)?v:0,(col&4)?v:0,(col&1)?v:0};fwrite(rgb,1,3,f);}fclose(f);}
static long run(Computer*c,int target,long limit){long i=0;while(cpu_get_pc(c->cpu)!=target && i<limit){compExec(c);i++;}return i;}
static void invoke(Computer*c,int adr){cpu_set_reg(c->cpu,"SP",0x7df0);memWr(c->mem,0x7df0,0x00);memWr(c->mem,0x7df1,0x7e);cpu_set_pc(c->cpu,adr);}
static int word(Computer*c,int a){return memRd(c->mem,a)+256*memRd(c->mem,a+1);}
static void setw(Computer*c,int a,int v){memWr(c->mem,a,v&255);memWr(c->mem,a+1,v>>8);}
static unsigned char expected[16384];
static int watch,verified,load_diff,passes,fails,main_len;
static void tick(Computer*c,long n){for(long i=0;i<n;i++){
 int pc=cpu_get_pc(c->cpu);
 if(watch && !verified && pc==0x8000){
    for(int j=0;j<main_len;j++) if(memRd(c->mem,0x8000+j)!=expected[38+j])load_diff++;
    for(int j=0;j<1000;j++) if(memRd(c->mem,0xb000+j)!=expected[38+main_len+j])load_diff++;
    verified=1;
 }
 if(watch && pc==SYM_MENURESULT){if(cpu_get_flag(c->cpu)&1)fails++;else passes++;}
 compExec(c);
 }}
static void enter(Computer*c){c->keyb->map[1]&=~1;tick(c,150000);comp_kbd_release(c);tick(c,500000);}
static void line(Computer*c,unsigned char *str,int len){int e=word(c,0x5c59);printf("EDIT E_LINE=%04x K_CUR=%04x WORKSP=%04x STKBOT=%04x STKEND=%04x PC=%04x\n",e,word(c,0x5c5b),word(c,0x5c61),word(c,0x5c63),word(c,0x5c65),cpu_get_pc(c->cpu));wr(c,e,str,len);memWr(c->mem,e+len,13);memWr(c->mem,e+len+1,0x80);setw(c,0x5c5b,e+len);setw(c,0x5c61,e+len+2);setw(c,0x5c63,e+len+2);setw(c,0x5c65,e+len+2);enter(c);}
static void key(Computer*c,int row,int mask,int caps){if(caps)c->keyb->map[7]&=~1;c->keyb->map[row]&=~mask;tick(c,120000);comp_kbd_release(c);tick(c,500000);}
static int rst(Computer*c,int fn,int a,int b,int de,int hl){
 int sp=cpu_get_sp(c->cpu);memWr(c->mem,0x5dc0,0xd7);cpu_set_reg(c->cpu,"A",a);cpu_set_reg(c->cpu,"BC",b*256+fn);cpu_set_reg(c->cpu,"DE",de);cpu_set_reg(c->cpu,"HL",hl);cpu_set_pc(c->cpu,0x5dc0);
 long n=0; int visits=0;while(cpu_get_pc(c->cpu)!=0x5dc1 && n<5000000){int pc=cpu_get_pc(c->cpu);if(pc==0xa727||pc==0xa785||pc==0xa7c4||pc==0xa7c9)visits++;compExec(c);n++;}printf("driver entry visits=%d ",visits);printf("rst %02x steps=%ld pc=%04x sp=%04x/%04x A=%02x F=%02x HL=%04x HLp=%04x DEp=%04x ST=%02x\n",fn,n,cpu_get_pc(c->cpu),cpu_get_sp(c->cpu),sp,cpu_get_reg(c->cpu,"A",NULL),cpu_get_flag(c->cpu),cpu_get_reg(c->cpu,"HL",NULL),cpu_get_reg(c->cpu,"HL'",NULL),cpu_get_reg(c->cpu,"DE'",NULL),c->ide->master->reg.state);fflush(stdout);assert(n<5000000);assert(cpu_get_sp(c->cpu)==sp);return cpu_get_flag(c->cpu)&1;
}
int main(int argc,char**argv){
 assert(argc>=4);Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);HardWare hw=*c->hw;hw.mapMem=croc_map;hw.out=croc_out;hw.in=croc_in;c->hw=&hw;c->reg[510]=0;c->reg[511]=0;vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);c->ide->master->type=IDE_ATA;c->ide->master->hasLBA=1;if(argc>4)ideSetImage(c->ide,IDE_MASTER,argv[4]);FILE*f=fopen(argv[1],"rb");assert(f&&fread(c->mem->romData,1,512*1024,f)==512*1024);fclose(f);compReset(c,RES_48);comp_kbd_release(c);tick(c,1500000);
 int n=strlen(argv[3]); assert((!strcmp(argv[3]+n-4,".TD0")?loadTD0(c,argv[3],0):loadDSK(c,argv[3],0))==ERR_OK);
 unsigned char dos[]={0xf9,0xc0,'1','5','6','1','6'};line(c,dos,sizeof dos);tick(c,1000000);unsigned char start[]={0xcf};line(c,start,sizeof start);for(int j=0;j<2;j++){tick(c,5000000);printf("after %d PC=%04x SP=%04x DOS=%d\n",(j+1)*5000000,cpu_get_pc(c->cpu),cpu_get_sp(c->cpu),c->flgDOS);char p[64];sprintf(p,"boot-%d.ppm",j);dump(c,p);}if(argc>5){int n=0;for(char*k=argv[5];*k;k++){if(*k=='d')key(c,3,16,1);if(*k=='u')key(c,3,8,1);if(*k=='e')key(c,1,1,0);if(*k=='s')key(c,6,2,0);if(*k=='z')key(c,3,1,0);if(*k==' ')key(c,0,1,0);if(*k=='.')tick(c,5000000);char path[64];sprintf(path,"nav-%02d.ppm",++n);dump(c,path);printf("key %c pc=%04x\n",*k,cpu_get_pc(c->cpu));}}rst(c,0x10,0,0,0,0);int cnf=cpu_get_reg(c->cpu,"HL'",NULL);printf("cnf=%04x cache=%04x\n",cnf,word(c,cnf+5));for(int j=0;j<80;j++)printf("%02x%c",memRd(c->mem,cnf+j),j%16==15?'\n':' ');fflush(stdout);assert(word(c,cnf+5)>0x7400);

wr(c,0x6f00,(const unsigned char*)"ide+6   ",8);assert(!rst(c,0x51,0xf8,7,0,0x6f00));int channel_id=cpu_get_reg(c->cpu,"A",NULL);int chan=cpu_get_reg(c->cpu,"HL'",NULL);int base=word(c,chan+4);printf("ide+6 channel=%04x base=%04x len=%d\n",chan,base,word(c,chan+6));assert(base>0x8000 && word(c,chan+6)==1279);for(int i=0;i<8;i++)assert(memRd(c->mem,chan+10+i)=="ide+6   "[i]);wr(c,0x6f00,(const unsigned char*)"ide+5   ",8);assert(rst(c,0x51,0xf8,7,0,0x6f00));puts("ide+5 not registered PASS");for(int dev=0;dev<8;dev++){assert(!rst(c,0x16,dev,0,0,0));int ptr=cpu_get_reg(c->cpu,"HL'",NULL);int driver=memRd(c->mem,ptr);printf("device %c channel %02x parameter %02x\n",'A'+dev,driver,memRd(c->mem,ptr+1));assert((driver==channel_id)==(dev>=1&&dev<=6));}puts("B-G attached to ide+6; A and H unaffected PASS");assert(memRd(c->mem,base+0x10)==16 && memRd(c->mem,base+0x11)==32);assert(word(c,base+0x14)==0 && word(c,base+0x16)==64 && word(c,base+0x22)==1024);puts("ide_tune geometry and offsets PASS");
assert(!rst(c,2,0,0,0,0));assert(!rst(c,1,0,0,0,0));
FILE*im=c->ide->master->file;unsigned char orig[1024],got[1024],want[1024];
for(int dev=1;dev<=2;dev++){
 long filebase=4096L+(dev==2?64L*16*32*512:0)+1359L*256;
 assert(!fseek(im,filebase,SEEK_SET));assert(fread(orig,1,1024,im)==1024);
 assert(!rst(c,0x1c,0,dev,0,0));assert(!rst(c,0x20,0,0,0,0));
 wr(c,0x6f00,(const unsigned char*)"readme  txt",11);assert(!rst(c,0x25,0,0,0,0x6f00));int d=cpu_get_reg(c->cpu,"HL'",NULL);printf("file dev=%d descriptor=%04x len=%d start=%d\n",dev,d,word(c,d+14),word(c,d+17));assert(word(c,d+14)==823&&word(c,d+17)==1359);
 assert(!rst(c,1,0,0,0,0));for(int pass=0;pass<2;pass++){cpu_set_reg(c->cpu,"IX",0x7000);assert(!rst(c,0x29,0,0,511,137));for(int i=0;i<511;i++)assert(memRd(c->mem,0x7000+i)==orig[137+i]);}puts("$rpart cold/warm 511 bytes across blocks PASS");
 assert(!rst(c,0x2b,0,3,1,0x7000));for(int i=0;i<768;i++)assert(memRd(c->mem,0x7000+i)==orig[256+i]);puts("$rifle blocks 1..3 PASS");
 assert(!rst(c,1,0,0,0,0));for(int pass=0;pass<2;pass++){assert(!rst(c,0x3d,0,0,2,0x7000));for(int i=0;i<256;i++)assert(memRd(c->mem,0x7000+i)==orig[512+i]);}puts("$rvblk cold/warm PASS");
 cpu_set_reg(c->cpu,"IX",0x7000);assert(rst(c,0x29,0,0,10,820));assert(cpu_get_reg(c->cpu,"A",NULL)==100);assert(rst(c,0x2b,0,2,3,0x7000));assert(cpu_get_reg(c->cpu,"A",NULL)==101);puts("EOF errors PASS");
 // Each operation tests an existing file in a temporary volume. Restore bytes before proceeding.
 for(int mode=0;mode<3;mode++){
  int offset=mode==0?137:256, len=mode==0?511:mode==1?512:256;
  memcpy(want,orig,1024);for(int i=0;i<len;i++)want[offset+i]=(i*73+19)^dev;
  for(int restore=0;restore<2;restore++){
   assert(!rst(c,2,0,0,0,0));assert(!rst(c,1,0,0,0,0));wr(c,0x7000,(restore?orig:want)+offset,len);
   if(mode==0){cpu_set_reg(c->cpu,"IX",0x7000);assert(!rst(c,0x2a,0,0,len,offset));}
   if(mode==1)assert(!rst(c,0x2c,0,2,1,0x7000));
   if(mode==2)assert(!rst(c,0x3e,0,0,1,0x7000));
   assert(!rst(c,2,0,0,0,0));assert(!rst(c,1,0,0,0,0));fflush(im);assert(!fseek(im,filebase,SEEK_SET));assert(fread(got,1,1024,im)==1024);assert(!memcmp(got,restore?orig:want,1024));
   cpu_set_reg(c->cpu,"IX",0x7000);assert(!rst(c,0x29,0,0,len,offset));for(int i=0;i<len;i++)assert(memRd(c->mem,0x7000+i)==(restore?orig:want)[offset+i]);
  }printf("%s write/read/restore PASS device %d\n",mode==0?"$wpart":mode==1?"$wifle":"$wvblk",dev);
 }
}
ideCloseFiles(c->ide);return 0;}
