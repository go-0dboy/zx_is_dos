from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess
root=Path(__file__).parent
src=next(root.glob('Xpeccy-*'))/'src/libxpeccy'
files=list(src.rglob('*.c'))
def compile(p):
 o=root/'obj'/((str(p.relative_to(src)).replace('/','_'))+'.o')
 if not o.exists():
  r=subprocess.run(['gcc','-std=gnu99','-O1','-DWORDS_LITTLE_ENDIAN','-DHAVEZLIB','-I'+str(src),'-I'+str(src.parent),'-c',str(p),'-o',str(o)],capture_output=True,text=True)
  if r.returncode: print(p,r.stderr,flush=True);return False
 return True
with ThreadPoolExecutor(max_workers=8) as ex: ok=all(list(ex.map(compile,files)))
print('BUILD',ok)
if not ok: raise SystemExit(1)
