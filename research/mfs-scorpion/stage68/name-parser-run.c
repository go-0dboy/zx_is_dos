/* Real BASIC ROM expression scanner used by the ROM2 name parser.
 * An initialized BASIC48 machine, then the firmware's ROM2 bridge copied
 * from #006B (as done by #0141), and controlled direct invocation of #1393.
 * Errors are observed at #05AC before the BASIC error unwinder. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <assert.h>
#include "spectrum.h"
#include "cpu/Z80/z80.h"
#include "croc_model.h"
#include "regions.h"
static unsigned char rom[524288],before[1048576];
static int mode,armed;
static int rd(Computer*c,int a,int m){
 int v=stdMRd(c,a,m);xAdr p=mem_get_xadr(c->mem,a);
 if(armed&&p.type==MEM_ROM){
  if(mode==1&&p.abs>=0x9385&&p.abs<0x93be){printf("Lab63 conflict ROM2 #%04x\n",p.abs&16383);exit(77);}
  if(mode==2&&patched_offset(p.abs)){fprintf(stderr,"Unexpected patched ROM read #%04x PC=%04x\n",p.abs,cpu_get_pc(c->cpu));exit(97);}
 }
 return v;
}
static void out(Computer*c,int p,int v){
 if(armed)assert(p==0x7ffd||p==0xfffd||p==0xbffd||(p&255)==0xfe);
 croc_out(c,p,v);
}
static unsigned getword(Computer*c,int a){return memRd(c->mem,a)|memRd(c->mem,a+1)<<8;}
static void word(Computer*c,int a,unsigned v){memWr(c->mem,a,v&255);memWr(c->mem,a+1,v>>8);}
static void tick(Computer*c,unsigned n){while(n--)compExec(c);}
static void key(Computer*c,int row,int col,int shift){if(shift)c->keyb->map[7]&=~1;c->keyb->map[row]&=~(1<<col);tick(c,100000);comp_kbd_release(c);tick(c,2000000);}
int main(int argc,char**argv){
 assert(argc==3);mode=atoi(argv[2]);
 FILE*f=fopen(argv[1],"rb");assert(f&&fread(rom,1,sizeof rom,f)==sizeof rom&&fgetc(f)==EOF);fclose(f);
 Computer*c=compCreate();assert(compSetHardware(c,"Pentagon1024SL"));memSetSize(c->mem,MEM_1M,MEM_512K);
 memcpy(c->mem->romData,rom,sizeof rom);HardWare h=*c->hw;h.mapMem=croc_map;h.out=out;h.in=croc_in;h.mrd=rd;h.mwr=stdMWr;c->hw=&h;
 c->reg[510]=c->reg[511]=0;vLayout lay={{448,320},{74,48},{64,32},{256,192},{0,0},32};comp_set_layout(c,&lay);
 difSetHW(c->dif,DIF_BDI);ide_set_type(c->ide,IDE_NEMO);compSetBaseFrq(c,3.5);compSetTurbo(c,1);compReset(c,RES_SHADOW);
 comp_kbd_release(c);tick(c,2000000);
 for(int i=0;i<4;i++)key(c,3,4,1);key(c,1,0,0);
 fprintf(stderr,"BASIC PC=%04x P7=%02x IY=%04x E_LINE=%04x STKBOT=%04x STKEND=%04x\n",cpu_get_pc(c->cpu),c->p7FFD,cpu_get_reg(c->cpu,"IY",NULL),getword(c,0x5c59),getword(c,0x5c63),getword(c,0x5c65));
 assert(c->flgROM&&!c->flgDOS);
 unsigned page=c->p7FFD&~16;
 unsigned line=getword(c,0x5c59);
 assert(line>=0x5ccb&&line<0x8000);
 memcpy(before,c->mem->ramData,sizeof before);
 for(unsigned run=0;run<2;run++)for(unsigned test=0;test<14;test++){
  unsigned len=test;char expr[64],expected[16];
  if(test<12){for(unsigned i=0;i<len;i++)expected[i]='A'+i;expected[len]=0;snprintf(expr,sizeof expr,"\"%s\"",expected);}
  else if(test==12){strcpy(expr,"(\"AB\"+\"cd\")");strcpy(expected,"ABcd");len=4;}
  else {strcpy(expr,"\"D: x y\"");strcpy(expected,"D: x y");len=6;}
  unsigned exprlen=strlen(expr);
  memcpy(c->mem->ramData,before,sizeof before);
  croc_page(c,0x7ffd,page);
  /* Exact ROM2 initialization sequence for the cross-ROM trampoline. */
  for(unsigned i=0;i<0x58;i++)memWr(c->mem,0x5b00+i,rom[0x8000+0x6b+i]);
  memWr(c->mem,0x5b5c,page);
  memWr(c->mem,0x5c3b,(memRd(c->mem,0x5c3b)&127)|(run?128:0));
  for(unsigned i=0;i<10;i++)memWr(c->mem,0x5b67+i,0xa5);
  memWr(c->mem,line,'!');
  for(unsigned i=0;i<exprlen;i++)memWr(c->mem,line+i+1,expr[i]);
  memWr(c->mem,line+exprlen+1,13);memWr(c->mem,line+exprlen+2,0x80);
  word(c,0x5c5d,line);
  /* Provide room beyond the test expression for the calculator stack. */
  word(c,0x5c61,line+exprlen+3);word(c,0x5c63,line+exprlen+3);word(c,0x5c65,line+exprlen+3);
  unsigned char code[]={0xf3,0xcd,0x93,0x13,0x76};
  for(unsigned i=0;i<sizeof code;i++)memWr(c->mem,0x8000+i,code[i]);
  cpu_set_reg(c->cpu,"IY",0x5c3a);cpu_set_reg(c->cpu,"A",0x21);cpu_set_reg(c->cpu,"BC",0);cpu_set_reg(c->cpu,"DE",0);cpu_set_reg(c->cpu,"HL",0);
  cpu_set_flag(c->cpu,0);cpu_set_reg(c->cpu,"SP",0xbff0);c->cpu->flgHALT=0;cpu_set_pc(c->cpu,0x8000);
  unsigned n=0,t=c->tickCount;armed=1;
  while(n++<100000&&cpu_get_pc(c->cpu)!=0x8004&&!(cpu_get_pc(c->cpu)==0x05ac&&!c->flgROM))compExec(c);
  armed=0;
  unsigned pc=cpu_get_pc(c->cpu);int error=(pc==0x05ac&&!c->flgROM);
  if(n>=100000||(pc!=0x8004&&!error)){fprintf(stderr,"timeout run=%u len=%u PC=%04x SP=%04x P7=%02x\n",run,len,pc,cpu_get_sp(c->cpu),c->p7FFD);return 2;}
  assert(error==(run&&(len==0||len>10)));
  assert(error||cpu_get_sp(c->cpu)==0xbff0);
  if(error){assert(getword(c,cpu_get_sp(c->cpu))==0x13bd);assert(memRd(c->mem,0x13bd)==0x21);}
  assert(c->p7FFD==page);
  for(unsigned i=0;i<10;i++){unsigned v=memRd(c->mem,0x5b67+i);assert(v==(run&&!error?(i<len?expected[i]:' '):0xa5));}
  assert(!memcmp(before+8*16384,c->mem->ramData+8*16384,sizeof before-8*16384));
  printf("run=%u case=%u len=%u error=%d PC=%04x SP=%04x A=%02x F=%02x BC=%04x DE=%04x HL=%04x CH_ADD=%04x STKEND=%04x name=",run,test,len,error,pc,cpu_get_sp(c->cpu),cpu_get_reg(c->cpu,"A",NULL),cpu_get_flag(c->cpu),cpu_get_reg(c->cpu,"BC",NULL),cpu_get_reg(c->cpu,"DE",NULL),cpu_get_reg(c->cpu,"HL",NULL),getword(c,0x5c5d),getword(c,0x5c65));
  for(unsigned i=0;i<10;i++)printf("%02x",memRd(c->mem,0x5b67+i));printf(" steps=%u T=%u\n",n,c->tickCount-t);fflush(stdout);
 }
 assert(!memcmp(c->mem->romData,rom,sizeof rom));return 0;
}
