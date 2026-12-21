from pathlib import Path
import subprocess,sys
r=Path(__file__).resolve().parent
src=r/'../stage4/Xpeccy-0.6.20260820/src/libxpeccy'
subprocess.run(['gcc',*(['-DSPLIT'] if '--split' in sys.argv else ['-DPACKED'] if '--packed' in sys.argv else []),'-std=gnu99','-O1','-DWORDS_LITTLE_ENDIAN','-DHAVEZLIB','-I'+str(src),'-I'+str(src.parent),'-c',str(r/'coverage-run.c'),'-o',str(r/'coverage-run.o')],check=True)
subprocess.run(['gcc','-o',str(r/('split-run' if '--split' in sys.argv else 'packed-run' if '--packed' in sys.argv else 'coverage-run')),str(r/'coverage-run.o'),*[str(p) for p in (r/'../stage4/headless/obj').glob('*.o') if p.name!='run.c.o'],'-lm','-ldl','-lz'],check=True)
