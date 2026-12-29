import os,runpy,tempfile
from pathlib import Path
f=runpy.run_path(str(Path(__file__).with_name('test-gap.py')))
run=f['run']; rec=f['rec'];pad=f['pad']
with tempfile.TemporaryDirectory() as d:
 run.__globals__['result']=Path(d)
 rows=[pad]+[rec(3,1024+i*512,512,f'd{i}') for i in range(34)]
 for count,slot,write in [(32,1,32),(33,1,0),(35,32,33),(35,0,0)]:
  os.environ['MFS_TEST_DELETE']=str(slot)
  t=rows[:count]
  run(f'delete-{count}-{slot}',t,gap=0,confirm=1,status='a5' if write else 'ea',write=write,table=t[:slot]+t[slot+1:] if write else None)
