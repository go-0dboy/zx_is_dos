"""Extend the Lab29 checked replay with Lab28 frame and Lab31 transition."""
from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
lab29=r.parent/'stage29'
s=(r.parent/'stage27/replay.c').read_text().split('static GlyphCapture',1)[0]
b=(lab29/'build-replay.py').read_text()
# Reuse the exact Lab29 checks, access policy, and startup, then extend them.
# The shared template contains no ROM bytes.
p=b.index("s=s.replace(")
q=b.index("(r/'replay.c').write_text(s)")
exec(b[p:q])
s=s.replace('#include "capture.h"\n#include "placement.h"',
'''#include "../stage29/capture.h"
#include "../stage29/placement.h"
#include "../stage28/capture.h"
#include "../stage28/placement.h"
#include "transition.h"''')
s=s.replace('range(a,START,LENGTH)','range(a,START,LENGTH)||range(a,TRANS,TRANS_LEN)||range(a,FRAME_START,FRAME_CODE_LEN)')
s=s.replace('range(a,FONT,2048)||range(a,IX_STATE','range(a,FONT,2048)||range(a,FRAME_START,FRAME_LEN)||range(a,SAVE,14)||range(a,0xe8a9,5)||range(a,IX_STATE')
s=s.replace('range(a,STRING,64)||range(a,0xff00,256))&&p.type','range(a,STRING,64)||range(a,SAVE,14)||range(a,ROW_BASE,2)||range(a,0xe8ab,1)||range(a,0xff00,256))&&p.type')
s=s.replace('static LineCapture g[5];','''static FrameCapture fr;
static unsigned char transfer[TRANS_LEN], frame_code[FRAME_LEN];
static unsigned frame_glyphs, cleared, attrs, nonzero, spaces, frames, menu_entered;
static LineCapture g[5];''')
s=s.replace('(c->cpu->regDE!=(after?p->post_de:p->de))','(c->cpu->regDE!=normalized_de(after?p->post_de:p->de))')
s=s.replace(' assert(!sd&&!xd&&!yd&&!rd);', ' if(xd)for(int z=0;z<16;z++)if(memRd(c->mem,IX_STATE+z)!=p->ix_before[z])fprintf(stderr,"IX offset %d actual=%02x expected=%02x\\n",z,memRd(c->mem,IX_STATE+z),p->ix_before[z]);assert(!sd&&!xd&&!yd&&!rd);')
s=s.replace('static unsigned regs_diff','''static unsigned normalized_de(unsigned de){return de==fr.ix+14?IX_STATE+14:de;}
static unsigned regs_diff''')
s=s.replace('assert(argc==7);','''assert(argc==9 || argc==10);
 get_file(argv[7],&fr,sizeof fr);get_file(argv[8],frame_code,sizeof frame_code);
 get_file("transition.bin",transfer,sizeof transfer);
 assert(sizeof fr==16128);
 const int negative=argc==10&&strcmp(argv[9],"skip-pixel")==0;
 if(negative){assert(transfer[T_PIXEL-TRANS]==0x36&&transfer[T_PIXEL-TRANS+1]==0);
   transfer[T_PIXEL-TRANS]=transfer[T_PIXEL-TRANS+1]=0;
 }''')
s=s.replace('copy_in(c,0x4000,g[0].screen_before,6912);copy_in(c,FONT,font,2048);copy_in(c,IX_STATE,g[0].ix_before,16);copy_in(c,IY_STATE,g[0].iy_before,64);',
'''assert(!memcmp(font,fr.font,2048));
 copy_in(c,FRAME_START,frame_code,sizeof frame_code);copy_in(c,TRANS,transfer,sizeof transfer);
 copy_in(c,0x4000,fr.screen_before,6912);copy_in(c,FONT,font,2048);copy_in(c,IX_STATE,fr.ix_before,16);copy_in(c,IY_STATE,fr.iy_before,64);copy_in(c,SAVE,fr.saved_before,14);
 memWr(c->mem,0xe8a9,0);memWr(c->mem,0xe8aa,fr.iy_before[47]);putword(c,0xe8ac,IX_STATE);''')
s=s.replace('putword(c,STACK,STOP);','putword(c,STACK-2,TRANS);')
s=s.replace('c->cpu->regSP=STACK;', 'c->cpu->regSP=STACK-2;')
s=s.replace('c->cpu->regA=g[0].a;c->cpu->regBC=g[0].bc;c->cpu->regDE=g[0].de;c->cpu->regHL=g[0].hl;',
'''c->cpu->regA=fr.a;c->cpu->regBC=fr.bc;c->cpu->regDE=fr.de;c->cpu->regHL=fr.hl;''')
s=s.replace('cpu_set_flag(c->cpu,g[4].f);','cpu_set_flag(c->cpu,fr.f);')
s=s.replace('cpu_set_pc(c->cpu,MENU);','cpu_set_pc(c->cpu,FRAME_START);')
s=s.replace('  if(pc==BRIDGE)check_bridge(c);','''
  if(pc==FRAME_CHECK){
   unsigned sd=diff(c,0x4000,fr.screen_after,6912),xd=diff(c,IX_STATE,fr.ix_after,16),yd=diff(c,IY_STATE,fr.iy_after,64),bd=diff(c,SAVE,fr.saved_after,14);
   assert(!sd&&!xd&&!yd&&!bd&&frame_glyphs==fr.glyphs);
   printf("FRAME screen_diff=%u ix_diff=%u iy_diff=%u save_diff=%u glyphs=%u\\n",sd,xd,yd,bd,frame_glyphs);frames++;
  }
  if(pc==T_PIXEL){cleared++;nonzero+=memRd(c->mem,c->cpu->regHL)!=0;}
  if(pc==T_ATTR)attrs++;
  if(pc==BRIDGE){
   if(!frames){assert(memRd(c->mem,IX_STATE+10)==8);frame_glyphs++;}
   else if(!menu_entered){assert(c->cpu->regA==0x20&&memRd(c->mem,IX_STATE+10)==6);spaces++;}
   else check_bridge(c);
  }
  if(pc==MENU){
   menu_entered=1;
   unsigned sd=diff(c,0x4000,g[0].screen_before,6912);
   printf("TRANSITION screen_diff=%u pixel_slots=%u nonzero_before=%u attribute_slots=%u spaces=%u\\n",sd,cleared,nonzero,attrs,spaces);fflush(stdout);
   if(negative){assert(sd>0&&nonzero==448);return 77;}
   assert(!sd&&cleared==448&&attrs==56&&spaces==1&&frames==1&&cpu_get_sp(c->cpu)==STACK);
  }''')
s=s.replace('cpu_set_flag(c->cpu,fr.f);','cpu_set_flag(c->cpu,fr.f);').replace(' // #14FD saves the caller\'s flags before XOR A; the captured highlight entry\n // is after that restoration and the flag-neutral LD/PUSH/CALL prefix.\n','')
(r/'replay.c').write_text(s)
root=r.parent/'stage4';src=root/'Xpeccy-0.6.20260820/src/libxpeccy'
subprocess.run(['gcc','-std=gnu99','-O1','-DWORDS_LITTLE_ENDIAN','-DHAVEZLIB','-I'+str(src),'-I'+str(src.parent),'-I'+str(r.parent/'stage22'),'-c',str(r/'replay.c'),'-o',str(r/'replay.o')],check=True)
subprocess.run(['gcc','-o',str(r/'replay'),str(r/'replay.o'),*[str(p) for p in (root/'headless/obj').glob('*.o') if p.name!='run.c.o'],'-lm','-ldl','-lz'],check=True)
