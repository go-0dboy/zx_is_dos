#!/usr/bin/env python3
"""Observe writes between the Lab28 frame checkpoint and Lab29 first line."""
from pathlib import Path
import subprocess

stage = Path(__file__).resolve().parent
src = stage.parent / "stage4/Xpeccy-0.6.20260820/src/libxpeccy"
stand = stage.parent / "stage4/headless/obj"
observer = stage.parent / "stage25/scorp-observer.c"
s = observer.read_text()
mark = "static void trace_out(Computer *c,int port,int val){"
assert s.count(mark) == 1
s = s.replace(mark, r'''
static cbHwMwr saved_gap_mwr;
static unsigned char before[6912], after[6912];
static int gap_active, gap_done, gap_steps, gap_pc, gap_bank;
static void gap_mwr(Computer *c,int addr,int value){
 xAdr a=mem_get_xadr(c->mem, addr);
 if(gap_active && a.type==MEM_RAM && a.abs/16384==5 && (a.abs&16383)<6912){
  unsigned old=c->mem->ramData[a.abs], off=a.abs&16383;
  printf("GAP_WRITE step=%d bank=%d pc=%04x off=%u old=%02x new=%02x\n",
         gap_steps,gap_bank,gap_pc,off,old,value&255);
 }
 saved_gap_mwr(c,addr,value);
}
static int gap_exec(Computer *c){
 int pc=cpu_get_pc(c->cpu);
 xAdr a=mem_get_xadr(c->mem,pc);
 if(phase==12 && a.type==MEM_ROM && a.abs/16384==5){
  if(pc==0x1676 && !gap_active && !gap_done){
   for(int i=0;i<6912;i++)before[i]=memRd(c->mem,0x4000+i);
   gap_active=1;
  }
  if(pc==0x1530 && gap_active){
   unsigned diff=0;
   for(int i=0;i<6912;i++){
    after[i]=memRd(c->mem,0x4000+i);
    if(before[i]!=after[i]){
     printf("GAP_DIFF off=%d old=%02x new=%02x\n",i,before[i],after[i]);
     diff++;
    }
   }
   printf("GAP_SUMMARY steps=%d changed=%u\n",gap_steps,diff);
   gap_active=0;gap_done=1;fflush(stdout);
  }
 }
 if(gap_active){
  gap_pc=pc;
  gap_bank=a.type==MEM_ROM?a.abs/16384:-(1+a.abs/16384);
  printf("GAP_EXEC step=%d bank=%d pc=%04x\n",++gap_steps,gap_bank,gap_pc);
 }
 return compExec(c);
}
#define compExec(c) gap_exec(c)
''' + mark, 1)
needle = "c->hw->out=trace_out;c->hw->in=trace_in;"
assert s.count(needle) == 1
s = s.replace(needle, needle+"saved_gap_mwr=c->hw->mwr;c->hw->mwr=gap_mwr;", 1)
needle = 'printf("post_keys PC='
lead, tail = s.rsplit(needle, 1)
s = lead + "if(!gap_done)return 89;\n    " + needle + tail
(stage / "gap.c").write_text(s)
subprocess.run(["gcc","-std=gnu99","-O1","-DWORDS_LITTLE_ENDIAN","-DHAVEZLIB",
                "-I"+str(src),"-I"+str(src.parent),"-c",str(stage/"gap.c"),
                "-o",str(stage/"gap.o")],check=True)
objs=sorted(p for p in stand.glob("*.o") if p.name!="run.c.o")
assert objs, stand
subprocess.run(["gcc","-o",str(stage/"gap"),str(stage/"gap.o"),*map(str,objs),
                "-lm","-ldl","-lz"],check=True)
