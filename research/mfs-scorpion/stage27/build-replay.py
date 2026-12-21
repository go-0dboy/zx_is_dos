from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
root=r.parent/'stage4';src=root/'Xpeccy-0.6.20260820/src/libxpeccy'
subprocess.run(['gcc','-std=gnu99','-O1','-DWORDS_LITTLE_ENDIAN','-DHAVEZLIB','-I'+str(src),'-I'+str(src.parent),'-I'+str(r.parent/'stage22'),'-c',str(r/'replay.c'),'-o',str(r/'replay.o')],check=True)
subprocess.run(['gcc','-o',str(r/'replay'),str(r/'replay.o'),*[str(p) for p in (root/'headless/obj').glob('*.o') if p.name!='run.c.o'],'-lm','-ldl','-lz'],check=True)
