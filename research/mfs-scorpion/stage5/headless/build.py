from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess,sys,shutil
root=Path(__file__).resolve().parent
src=root.parent/'Xpeccy-0.6.20260820/src/libxpeccy'
obj=root/'obj'
if '--clean' in sys.argv and obj.exists(): shutil.rmtree(obj)
obj.mkdir(exist_ok=True)
# Conservative rebuild: a modified header or build recipe invalidates every object.
header_stamp=max([Path(__file__).stat().st_mtime]+[p.stat().st_mtime for p in src.rglob('*.h')])
files=list(src.rglob('*.c'))+[root/'run.c']
def compile(p):
 o=obj/((str(p.relative_to(src)).replace('/','_') if p.is_relative_to(src) else 'run.c')+'.o')
 if not o.exists() or max(p.stat().st_mtime,header_stamp)>o.stat().st_mtime:
  r=subprocess.run(['gcc','-std=gnu99','-O1','-DWORDS_LITTLE_ENDIAN','-DHAVEZLIB','-I'+str(src),'-I'+str(src.parent),'-c',str(p),'-o',str(o)],capture_output=True,text=True)
  if r.returncode: print(p,r.stderr);raise RuntimeError(p)
 return str(o)
with ThreadPoolExecutor(max_workers=8) as ex: objects=list(ex.map(compile,files))
subprocess.run(['gcc','-o',str(root/'xpeccy-headless'),*objects,'-lm','-ldl','-lz'],check=True)

