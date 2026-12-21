from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
src=r/'../stage4/Xpeccy-0.6.20260820/src/libxpeccy'
subprocess.run(['gcc','-std=gnu99','-O1','-DWORDS_LITTLE_ENDIAN','-DHAVEZLIB','-I'+str(src),'-I'+str(src.parent),'-c',str(r/'boot-install-run.c'),'-o',str(r/'boot-install-run.o')],check=True)
subprocess.run(['gcc','-o',str(r/'boot-install-run'),str(r/'boot-install-run.o'),*[str(p) for p in (r/'../stage4/headless/obj').glob('*.o') if p.name!='run.c.o'],'-lm','-ldl','-lz'],check=True)
