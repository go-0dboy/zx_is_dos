from pathlib import Path
import subprocess,sys
r=Path(__file__).resolve().parent
src=r/'../stage4/Xpeccy-0.6.20260820/src/libxpeccy'
subprocess.run(['gcc','-std=gnu99','-O1','-DWORDS_LITTLE_ENDIAN','-DHAVEZLIB','-I'+str(src),'-I'+str(src.parent),'-c',str(r/'fat-run.c'),'-o',str(r/'fat-run.o')],check=True)
subprocess.run(['gcc','-o',str(r/(sys.argv[1] if len(sys.argv)>1 else 'fat-run')),str(r/'fat-run.o'),*[str(p) for p in (r/'../stage4/headless/obj').glob('*.o') if p.name!='run.c.o'],'-lm','-ldl','-lz'],check=True)
