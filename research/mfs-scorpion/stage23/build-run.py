from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
s=r.parent/'stage16'
if not s.is_dir():s=r.parent/'stage16-restored'
src=r.parent/'stage4/Xpeccy-0.6.20260820/src/libxpeccy'
subprocess.run(['gcc','-std=gnu99','-O1','-DWORDS_LITTLE_ENDIAN','-DHAVEZLIB','-I'+str(src),'-I'+str(src.parent),'-I'+str(s),'-c',str(r/'overlay-run.c'),'-o',str(r/'overlay-run.o')],check=True)
subprocess.run(['gcc','-o',str(r/'overlay-run'),str(r/'overlay-run.o'),*[str(p) for p in (r.parent/'stage4/headless/obj').glob('*.o') if p.name!='run.c.o'],'-lm','-ldl','-lz'],check=True)
