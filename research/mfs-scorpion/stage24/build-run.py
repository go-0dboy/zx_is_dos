from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
base=r.parent/'stage4'
src=base/'Xpeccy-0.6.20260820/src/libxpeccy'
for n,inc in [('shared-run','stage22'),('creator-run','stage16-restored')]:
    include=r.parent/inc
    if not include.exists():include=r.parent/'stage16'
    subprocess.run(['gcc','-std=gnu99','-O1','-DWORDS_LITTLE_ENDIAN','-DHAVEZLIB','-I'+str(src),'-I'+str(src.parent),'-I'+str(include),'-c',str(r/(n+'.c')),'-o',str(r/(n+'.o'))],check=True)
    subprocess.run(['gcc','-o',str(r/n),str(r/(n+'.o')),*[str(p) for p in (base/'headless/obj').glob('*.o') if p.name!='run.c.o'],'-lm','-ldl','-lz'],check=True)
