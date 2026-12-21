import subprocess,pathlib
root=pathlib.Path(__file__).resolve().parent
src=root.parent/'stage2/Xpeccy-0.6.20260820/src/libxpeccy'
subprocess.run(['gcc','-std=gnu99','-O1','-DWORDS_LITTLE_ENDIAN','-DHAVEZLIB','-I'+str(src),'-I'+str(src.parent),'-c',str(root/'navigator-run.c'),'-o',str(root/'navigator-run.o')],check=True)
subprocess.run(['gcc','-o',str(root/'navigator-run'),str(root/'navigator-run.o'),*[str(p) for p in (root.parent/'stage2/headless/obj').glob('*.o') if p.name!='run.c.o'],'-lm','-ldl','-lz'],check=True)
