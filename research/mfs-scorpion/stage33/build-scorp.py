from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
s=(r.parent/'stage32/build-reference.py').read_text()
s=s.replace("if(a.type==MEM_ROM&&a.abs/16384==5&&","""if(a.type==MEM_ROM&&a.abs/16384==6&&(pc==0x2a22||pc==0x2a24||pc==0x2b77||pc==0x2b7a||pc==0x250a||pc==0x2564))
   printf("PARENT phase=%d pc=%04x A=%02x F=%02x IX=%04x SP=%04x\\n",phase,pc,c->cpu->regA,cpu_get_flag(c->cpu),c->cpu->regIX,cpu_get_sp(c->cpu));
  if(a.type==MEM_ROM&&a.abs/16384==5&&""")
s=s.replace("a=s.index('static int scorp_run')", """s=s.replace('if(lba!=2||', 'if(phase!=0||lba!=2||')
a=s.index('static int scorp_run')""")
exec(compile(s,str(r/'build-reference.py'),'exec'))
