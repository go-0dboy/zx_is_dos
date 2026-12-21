#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
#include <sys/stat.h>
#include <limits.h>
#include <unistd.h>
#include "spectrum.h"
#include "cpu/Z80/z80.h"
#include "filetypes/filetypes.h"
#include "croc_model.h"
#include "symbols.h"
#include "driver-symbols.h"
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
static int dbgbase;
static void tick(Computer*c,long n){for(long i=0;i<n;i++){
 int pc=cpu_get_pc(c->cpu);
 if(dbgbase && (pc==dbgbase+OFF_NEW_WRITE || pc==dbgbase+OFF_REJECT)){
 int hl=cpu_get_reg(c->cpu,"HL",NULL),de=cpu_get_reg(c->cpu,"DE",NULL),bc=cpu_get_reg(c->cpu,"BC",NULL);
 printf("DRIVER %s HL=%04x DE=%04x BC=%04x SP=%04x data=",pc==dbgbase+OFF_REJECT?"REJECT":"WRITE",hl,de,bc,cpu_get_sp(c->cpu));
 for(int j=0;j<64;j++)printf("%02x",memRd(c->mem,(hl+j)&65535));puts("");}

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
static int wc,rc,allow_write,format_active;
static void gate(const char *path){
 struct stat st,b; char real[PATH_MAX],cwd[PATH_MAX];
 if(lstat(path,&st)||!S_ISREG(st.st_mode)||st.st_nlink!=1||st.st_size!=256901632||
    !realpath(path,real)||!getcwd(cwd,sizeof cwd)||
    strncmp(real,cwd,strlen(cwd))||real[strlen(cwd)]!='/'||
    strcmp(real+strlen(real)-4,".hdi")||
    strstr(real,"/fixture")!=NULL){
   fprintf(stderr,"Independent clone inside stage18 required\n");exit(96);
 }
}
static void bounded_out(Computer*c,int port,int val){
 if(c->flgBDI&&(port&255)==0x1f&&(((val&0xe0)==0xa0)||((val&0xf0)==0xf0))){
    fprintf(stderr,"Blocked floppy WRITE command %02x\n",val);exit(95);
 }
 if((port&255)==0xf0){
   ATADev*d=c->ide->master;
   unsigned n=d->reg.count?d->reg.count:256;
   unsigned lba=d->reg.sec+((unsigned)d->reg.cyl<<8)+((unsigned)(d->reg.head&15)<<24);
   if(val==0x30||val==0x31){
      if(!format_active||!allow_write||!(d->reg.head&HDF_LBA)||(d->reg.head&HDF_DRV)||n!=1||lba<38408||lba+n>40456){fprintf(stderr,"BLOCKED WRITE lba=%u count=%u head=%02x PC=%04x\n",lba,n,d->reg.head,cpu_get_pc(c->cpu));exit(95);}
      const char*stop=getenv("LAB18_STOP_BEFORE_WRITE");
      if(stop&&atoi(stop)==wc+1){printf("INJECT STOP BEFORE WRITE %d LBA=%u\n",wc+1,lba);fflush(stdout);ideCloseFiles(c->ide);exit(94);}
      wc++;printf("ATA WRITE lba=%u n=%u\n",lba,n);
 if(dbgbase){printf("  physical logical=%04x ptr=%04x block1=",word(c,dbgbase+OFF_LOGICAL),word(c,dbgbase+OFF_USER_PTR));
 for(int j=0;j<64;j++)printf("%02x",memRd(c->mem,dbgbase+OFF_SECTOR_BUF+256+j));puts("");}fflush(stdout);
   } else if(val==0x20||val==0x21){rc++;if(lba>=38408&&lba<43008){printf("ATA READ target lba=%u n=%u\n",lba,n);fflush(stdout);}}
   else if(val!=0xec&&val!=0x10){fprintf(stderr,"Unsupported ATA command %02x\n",val);exit(95);}
 }
 croc_out(c,port,val);
}
static void press(Computer*c,char k){
 if(k=='.'){tick(c,2000000);return;} if(k=='@'){tick(c,30000000);return;}
 if(k=='!'){key(c,1,1,0);return;}
 if(k=='~'){key(c,0,1,0);return;}
 if(k=='^'){key(c,3,8,1);return;}
 if(k=='v'){key(c,3,16,1);return;}
 if(k=='<'){key(c,4,16,1);return;}
 if(k=='>'){key(c,3,4,1);return;}
 
 // row 1 has ENTER L K J H, row 0 SPACE SYM M N B.
 const char* fixed[]={"  mnb"," lkjh","poiuy","09876","12345","qwert","asdfg"," zxcv"};
 if(k>='A'&&k<='Z')k=k-'A'+'a';
 for(int r=0;r<8;r++)for(int n=0;n<5;n++)if(fixed[r][n]==k){key(c,r,1<<n,0);return;}
 fprintf(stderr,"Bad key %c\n",k);exit(2);
}
int main(int argc,char**argv){
 assert(argc==7);gate(argv[4]);allow_write=getenv("LAB18_WRITE")&&!strcmp(getenv("LAB18_WRITE"),"YES");Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);HardWare hw=*c->hw;hw.mapMem=croc_map;hw.out=bounded_out;hw.in=croc_in;c->hw=&hw;c->reg[510]=0;c->reg[511]=0;vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);c->ide->master->type=IDE_ATA;c->ide->master->hasLBA=1;ideSetImage(c->ide,IDE_MASTER,argv[4]);assert(c->ide->master->file);if(!allow_write){fclose(c->ide->master->file);c->ide->master->file=fopen(argv[4],"rb");assert(c->ide->master->file);}FILE*f=fopen(argv[1],"rb");assert(f&&fread(c->mem->romData,1,512*1024,f)==512*1024);fclose(f);compReset(c,RES_48);comp_kbd_release(c);tick(c,1500000);
 int n=strlen(argv[3]); assert((!strcmp(argv[3]+n-4,".TD0")?loadTD0(c,argv[3],0):loadDSK(c,argv[3],0))==ERR_OK);
 unsigned char dos[]={0xf9,0xc0,'1','5','6','1','6'};line(c,dos,sizeof dos);tick(c,1000000);unsigned char start[]={0xcf};line(c,start,sizeof start);for(int j=0;j<2;j++){tick(c,5000000);printf("after %d PC=%04x SP=%04x DOS=%d\n",(j+1)*5000000,cpu_get_pc(c->cpu),cpu_get_sp(c->cpu),c->flgDOS);char p[64];sprintf(p,"boot-%d.ppm",j);dump(c,p);}if(argc>5){int n=0;for(char*k=argv[5];*k;k++){if(*k=='d')key(c,3,16,1);if(*k=='u')key(c,3,8,1);if(*k=='e')key(c,1,1,0);if(*k=='s')key(c,6,2,0);if(*k=='z')key(c,3,1,0);if(*k==' ')key(c,0,1,0);if(*k=='.')tick(c,5000000);char path[64];sprintf(path,"nav-%02d.ppm",++n);dump(c,path);printf("key %c pc=%04x\n",*k,cpu_get_pc(c->cpu));}}
  int guardbase=0;
  for(int x=0x8000;x<0xe000;x++)if(word(c,x)==x+0x29&&word(c,x+2)==x+0x87&&word(c,x+4)==x+0xc6&&memRd(c->mem,x+OFF_NEW_INIT)==0xfe&&memRd(c->mem,x+OFF_NEW_INIT+1)==0xfe){guardbase=x;break;}
  printf("LBA_BASE=%04x\n",guardbase);dbgbase=guardbase;
  if(!guardbase){fprintf(stderr,"Guarded driver missing\n");return 4;}
  // Launch real iS-DOS EXEC via RST 10h, C=48h. Type into actual program UI.
  const char* cmd=argv[6];char linebuf[160];assert(strlen(cmd)<150);snprintf(linebuf,sizeof(linebuf),"%s\r",cmd);
  wr(c,0x7100,(unsigned char*)linebuf,strlen(linebuf));memWr(c->mem,0x7000,0xd7);cpu_set_reg(c->cpu,"A",0);cpu_set_reg(c->cpu,"BC",0x48);cpu_set_reg(c->cpu,"HL",0x7100);cpu_set_pc(c->cpu,0x7000);
  format_active=1;tick(c,1200000);dump(c,"format-00.ppm");printf("COMMAND %s PC=%04x SP=%04x A=%02x F=%02x\n",cmd,cpu_get_pc(c->cpu),cpu_get_sp(c->cpu),cpu_get_reg(c->cpu,"A",NULL),cpu_get_flag(c->cpu));
  int step=0;
  const char* keys=getenv("LAB18_KEYS")?getenv("LAB18_KEYS"):"";
  int interactive=getenv("LAB18_INTERACTIVE")!=NULL;
  for(;;){
    int k=*keys?(unsigned char)*keys++:interactive?getchar():EOF;
    if(k==EOF||k=='#')break;
    if(k=='\n'||k=='\r')continue;
    press(c,(char)k);char path[64];sprintf(path,"format-%02d.ppm",++step);dump(c,path);
    printf("key %c PC=%04x SP=%04x A=%02x F=%02x writes=%d reads=%d snapshot=%s\n",k,cpu_get_pc(c->cpu),cpu_get_sp(c->cpu),cpu_get_reg(c->cpu,"A",NULL),cpu_get_flag(c->cpu),wc,rc,path);fflush(stdout);
  }
  printf("END PC=%04x WRITE=%d READ=%d\n",cpu_get_pc(c->cpu),wc,rc);printf("SCAN=%02x SKIPPED=%u VIRTUAL_BPC=%d END=%d\n",memRd(c->mem,guardbase+OFF_SCAN_STATE),memRd(c->mem,guardbase+OFF_SKIPPED),word(c,guardbase+0x22),word(c,guardbase+0x24));
  for(int i=2;i<8;i++){int m=guardbase+OFF_DEVICE_MAP+i*8;printf("DEVICE %d LBA=%u BLOCKS=%d SLOT=%u STATE=%u\n",i,(unsigned)word(c,m)|((unsigned)word(c,m+2)<<16),word(c,m+4),memRd(c->mem,m+6),memRd(c->mem,m+7));}
  ideCloseFiles(c->ide);return 0;
}
