"""Exact root and LBA0 changes, including refused operations on independent HDI."""
from pathlib import Path
import tempfile,subprocess,os,runpy,struct,re
r=Path(__file__).resolve().parent
f=runpy.run_path(str(r/'test-gap.py'));rec=f['rec'];pad=f['pad']
def run(name,rows,flag,slot,status,*,confirm=1,flush='50',expected=None,fail=0):
 with tempfile.TemporaryDirectory() as d:
  p=Path(d)/'disk.hdi';f['create'](p,rows,False)
  with p.open('r+b') as w:w.seek(512+446);w.write(bytes([flag]))
  before=f['sha'](p)
  env={**os.environ,'MFS_TEST_ACTIVE':str(slot),'MFS_ACTIVE_BIN':str(r/'active.bin'),'MFS_FLUSH_PROFILE':flush}
  if expected is not None or fail:env.update(MFS_ROOT_ORDER=f'{32+slot//32},0',MFS_DENY_WRITE=str(fail))
  cmd=[r/'gap-run',r/'creator.bin',r/'base-common.bin',p,'0','3','256','toggle',str(confirm),'0','0','32' if expected is not None or fail else '0',r/'helper.bin','0','0',r/'shared.bin']
  q=subprocess.run(cmd,capture_output=True,text=True,cwd=d,env=env,timeout=40)
  assert q.returncode==0 and 'STATUS='+status in q.stdout,(name,q.stdout,q.stderr)
  if expected is None and not fail:assert before==f['sha'](p)
  elif expected is not None:
   with p.open('r+b') as w:
    w.seek(512+446);assert w.read(1)==bytes([flag^0x80]);w.seek(33*512+slot*16);assert w.read(1)==bytes([expected])
    w.seek(512+446);w.write(bytes([flag]));w.seek(33*512+slot*16);w.write(bytes([rows[slot][0]]))
   assert before==f['sha'](p)
  elif fail==2:
   with p.open('r+b') as w:
    w.seek(512+446);assert w.read(1)==bytes([flag]);w.seek(33*512+slot*16);assert w.read(1)==bytes([rows[slot][0]^0x80]);w.seek(33*512+slot*16);w.write(bytes([rows[slot][0]]))
   assert before==f['sha'](p)
  print(name,q.stdout.strip().replace('\n',' | '),flush=True)
rows=[pad,rec(3,1024,512,'sys'),rec(3,1536,512,'data')]
run('preview',rows,0,1,'a6',confirm=0)
run('activate',rows,0,1,'a5',expected=0x83)
active=[pad,rec(0x83,1024,512,'sys'),rows[2]]
run('deactivate',active,0x80,1,'a5',expected=3)
run('other-active',active,0x80,2,'ea')
run('mismatch',rows,0x80,1,'ea')
run('no-flush',rows,0,1,'ea',flush='00')
run('pad',rows,0,0,'ea')
many=[pad]+[rec(3,1024+i*512,512,f'd{i}') for i in range(33)]
run('second-sector',many,0,32,'a5',expected=0x83)
run('interrupted',rows,0,1,'e8',fail=2)
