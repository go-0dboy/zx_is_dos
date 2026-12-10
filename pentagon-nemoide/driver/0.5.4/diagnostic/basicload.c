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
    for(int j=0;j<1125;j++) if(memRd(c->mem,0xb000+j)!=expected[38+main_len+j])load_diff++;
    verified=1;
 }
 if(watch && pc==SYM_MENURESULT){if(cpu_get_flag(c->cpu)&1)fails++;else passes++;}
 compExec(c);
 }}
static void enter(Computer*c){c->keyb->map[1]&=~1;tick(c,150000);comp_kbd_release(c);tick(c,500000);}
static void line(Computer*c,unsigned char *str,int len){int e=word(c,0x5c59);printf("EDIT E_LINE=%04x K_CUR=%04x WORKSP=%04x STKBOT=%04x STKEND=%04x PC=%04x\n",e,word(c,0x5c5b),word(c,0x5c61),word(c,0x5c63),word(c,0x5c65),cpu_get_pc(c->cpu));wr(c,e,str,len);memWr(c->mem,e+len,13);memWr(c->mem,e+len+1,0x80);setw(c,0x5c5b,e+len);setw(c,0x5c61,e+len+2);setw(c,0x5c63,e+len+2);setw(c,0x5c65,e+len+2);enter(c);}
int main(int argc,char**argv){
 if(argc<7)return 2; Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);HardWare hw=*c->hw;hw.mapMem=croc_map;hw.out=probe_out;hw.in=probe_in;c->hw=&hw;c->reg[510]=0;c->reg[511]=0;vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO); c->ide->master->type=IDE_ATA;c->ide->master->hasLBA=1;if(strcmp(argv[3],"none")){ideSetImage(c->ide,IDE_MASTER,argv[3]);assert(c->ide->master->file);}FILE*f=fopen(argv[1],"rb");assert(f);assert(fread(c->mem->romData,1,512*1024,f)==512*1024);fclose(f);
 compReset(c,RES_48);comp_kbd_release(c);for(long n=0;n<1500000;n++)compExec(c);
 printf("ROM boot PC=%04x SP=%04x IY=%04x DOS=%d\n",cpu_get_pc(c->cpu),cpu_get_sp(c->cpu),cpu_get_reg(c->cpu,"IY",NULL),c->flgDOS);
 if(!strcmp(argv[4],"extract")) {assert(loadTD0(c,argv[2],0)==ERR_OK);unsigned char raw[2048];int off=0x48d*256;int tr=off/5120, sec=(off%5120)/1024+1, skip=off%1024;printf("extract track=%d sec=%d skip=%d\n",tr,sec,skip);assert(diskGetSectorData(c->dif->flp[0],tr,sec,raw,1024));if(sec==5){tr++;sec=0;}assert(diskGetSectorData(c->dif->flp[0],tr,sec+1,raw+1024,1024));f=fopen(argv[5],"wb");fwrite(raw+skip,1,1120,f);fclose(f);return 0;}
 int sl=strlen(argv[2]); int loaderr=(sl>4 && !strcmp(argv[2]+sl-4,".scl"))?loadSCL(c,argv[2],0):loadTRD(c,argv[2],0);assert(loaderr==ERR_OK);unsigned char dir[256], code[16384];assert(diskGetSectorData(c->dif->flp[0],0,1,dir,256));int len=dir[11]+256*dir[12],cnt=dir[13];printf("TRD file %.9s len=%d sectors=%d start=%d:%d\n",dir,len,cnt,dir[15],dir[14]);assert(diskGetSectorsData(c->dif->flp[0],dir[15],dir[14]+1,code,cnt));
 // The ROM performs all loading. Verify at first entry before any mutable data changes.
 memcpy(expected,code,cnt*256);main_len=SYM_MAIN_END-0x8000;
 unsigned char dos[]={0xf9,0xc0,'1','5','6','1','6'};
 line(c,dos,sizeof dos);tick(c,1000000);printf("DOS prompt PC=%04x DOS=%d\n",cpu_get_pc(c->cpu),c->flgDOS);
 unsigned char start[]={0xf7,'"','N','E','M','O','D','I','A','G','"'};
 watch=1;line(c,start,sizeof start);tick(c,18000000);
 printf("ROM RUN: entry reached=%d payload differences=%d RAMTOP=%04x PROG=%04x PC=%04x\n",verified,load_diff,word(c,0x5cb2),word(c,0x5c53),cpu_get_pc(c->cpu));
 if(!verified || load_diff || word(c,0x5cb2)!=0x7fff) return 6;
 dump(c,"menu-start.ppm");
 const char*keys=argv[4];int fault=getenv("PROBE_FAULT")!=NULL,absent=!strcmp(argv[3],"none");
 unsigned char oldscreen[6912];int idx=0,pending=0;
 for(const char*k=keys;*k;k++){
  if((*k<'0'||*k>'9') && !(*k>='A' && *k<='G') && *k!='W')return 2;
  int num=*k=='W'?17:*k>='A'?10+*k-'A':*k-'0',r=num==17?5:(num==15||num==16)?6:num==14?5:num==13?6:num==12?7:num==11?0:num==10?6:num>=1&&num<=5?4:3, mask=num==17?2:num==15?8:num==16?16:num==14?4:num==13?4:num==12?8:num==11?16:num==10?1:num>=1&&num<=5?1<<(num-1):num==0?1:1<<(10-num);
  int prevpass=passes,prevfail=fails,locked=memRd(c->mem,SYM_LOCKED);
  if(locked)for(int j=0;j<6912;j++)oldscreen[j]=memRd(c->mem,0x4000+j);
  c->keyb->map[r]&=~mask;tick(c,150000);comp_kbd_release(c);tick(c,1500000);
  if(!locked && !pending && (num==15 || num==16)){assert(passes==prevpass && fails==prevfail);pending=1;printf("await confirmation commands=%d\n",write_commands);dump(c,"confirm.ppm");continue;}
  int cancelled=pending && num!=17;pending=0;
  for(long z=0;z<80 && num!=0 && num!=6 && !locked && passes==prevpass && fails==prevfail;z++)tick(c,1000000);
  printf("key=%d PASS=%d FAIL=%d stage=%02x status=%02x locked=%d PC=%04x\n",num,passes,fails,memRd(c->mem,SYM_STAGE),memRd(c->mem,SYM_STATUS),memRd(c->mem,SYM_LOCKED),cpu_get_pc(c->cpu));
  char path[80];snprintf(path,sizeof path,"screen-%02d-key%d.ppm",++idx,num);dump(c,path);
  if(num==6){if(cpu_get_pc(c->cpu)>=0x4000)return 9;break;}
  if(locked){assert(passes==prevpass && fails==prevfail);for(int j=0;j<6912;j++)assert(oldscreen[j]==memRd(c->mem,0x4000+j));continue;}
  if(cancelled){assert(fails==prevfail+1 && passes==prevpass && memRd(c->mem,SYM_STAGE)==0xfd && write_commands==0);continue;}
  if(num==0){assert(passes==prevpass && fails==prevfail);continue;}
  if((num==17 && write_injected) || absent || (fault && num==3) || (early_count && num==12) || (getenv("PROBE_NO_DRQ") && num==12)){assert(fails==prevfail+1 && passes==prevpass);if(fault || early_count)assert(memRd(c->mem,SYM_LOCKED)==1);}
  else assert(passes==prevpass+1 && fails==prevfail);
  if(!absent && (num==8 || num==11 || num==13 || num==14)){int n=word(c,SYM_MATRIX_DONE),skip=word(c,SYM_MATRIX_SKIP);printf("matrix passed=%d skipped=%d\n",n,skip);assert(n+skip==56 && n>0);}
  if(num==17){printf("write patterns=%d commands=%d injected=%d\n",word(c,SYM_WRITEPASSED),write_commands,write_injected);if(getenv("WRITE_ABRT")){assert(write_injected && !memRd(c->mem,SYM_LOCKED));}if(getenv("WRITE_STALL")){assert(write_injected && memRd(c->mem,SYM_LOCKED) && write_commands==2);}}
  if(!absent && num==9)printf("ATA sectors read=%u\n",(unsigned)word(c,SYM_LBALO)+65536u*word(c,SYM_LBAHI));
  if(!absent && num==10)printf("driver sectors read=%d\n",word(c,SYM_DRVSECTORS));
  // Assert fixed title/footer attributes; tests must not have scrolled.
  for(int j=0;j<32;j++){assert(memRd(c->mem,0x5800+j)==0x4f);assert(memRd(c->mem,0x5800+23*32+j)==0x4f);}
 }
 printf("SUMMARY PASS=%d FAIL=%d injected=%d early_count=%d nodrq_reads=%d write_commands=%d\n",passes,fails,injected,early_count,nodrq_reads,write_commands);ideCloseFiles(c->ide);return 0;
}
