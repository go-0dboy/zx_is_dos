"""A few exact-recovery negative checks without repeating guest execution."""
from pathlib import Path
import tempfile,runpy,shutil
from recover import h_plan,recover_h
f=runpy.run_path(str(Path(__file__).with_name('test-gap.py')))
create,rec,pad=f['create'],f['rec'],f['pad'];create.__globals__['cap']=40960
with tempfile.TemporaryDirectory() as name:
 d=Path(name);before=d/'before.hdi';broken=d/'broken.hdi'
 rows=[pad]+[rec(3,1024+(i-1)*512+3000,512,f'd{i:02}') for i in range(1,35)]
 create(before,rows,False);plan=h_plan(before,1,1)
 def fixture(n):
  if broken.exists():broken.unlink()
  shutil.copyfile(before,broken)
  with broken.open('r+b') as w:
   for off,_,new in plan[:n]:w.seek(off);w.write(new)
 def refuse(name,slot=1,count=1):
  out=d/(name+'.hdi')
  try:recover_h(before,broken,out,slot,count)
  except ValueError:assert not out.exists();print(name,'PASS refused',flush=True)
  else:raise AssertionError('accepted '+name)
 fixture(1);refuse('wrong-count',count=2);refuse('wrong-gap',slot=2)
 fixture(1)
 with broken.open('r+b') as w:
  off,_,new=plan[1];w.seek(off);w.write(new[:-1]+b'X')
 refuse('torn-second-child')
 fixture(3)
 with broken.open('r+b') as w:w.seek(33*512+1);w.write(b'X')
 refuse('changed-first-root')
 fixture(0);refuse('unchanged')
