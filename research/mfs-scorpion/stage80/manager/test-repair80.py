"""Repair only MBR active flag; full image comparison after expected byte."""
from pathlib import Path
import os,tempfile,subprocess,runpy
r=Path(__file__).resolve().parent
f=runpy.run_path(str(r/'test-gap.py'));rec=f['rec'];pad=f['pad']
def run(name,flag,types,status,*,repair=None,flush='50',child_bad=False):
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp)/'disk.hdi';rows=[pad]+[rec(t,1024+i*512,512,f'v{i}') for i,t in enumerate(types)]
  f['create'](p,rows,False)
  with p.open('r+b') as w:w.seek(512+446);w.write(bytes([flag]))
  before=f['sha'](p)
  env={**os.environ,'MFS_TEST_RECALC':'1','MFS_ACTIVE_BIN':str(r/'active.bin'),'MFS_FLUSH_PROFILE':flush}
  if repair is not None:env['MFS_REPAIR_EXPECT']=f'{repair:02x}'
  cmd=[r/'gap-run',r/'creator.bin',r/'base-common.bin',p,'0','0','0','','1' if repair is not None else '0','0','0','1' if repair is not None else '0',r/'helper.bin','0','0',r/'shared.bin']
  q=subprocess.run(cmd,cwd=tmp,env=env,capture_output=True,text=True,timeout=40)
  assert q.returncode==0 and 'STATUS='+status in q.stdout,(name,q.stdout,q.stderr)
  if status=='a5':
   with p.open('r+b') as w:w.seek(512+446);assert w.read(1)==bytes([repair]);w.seek(512+446);w.write(bytes([flag]))
  assert f['sha'](p)==before
  print(name,q.stdout.splitlines()[-1],flush=True)
run('valid',0x80,[0x83,3],'a6')
run('preview-set',0,[0x83,3],'a7')
run('preview-clear',0x80,[3,3],'a7')
run('commit-set',0,[0x83,3],'a5',repair=0x80)
run('commit-clear',0x80,[3,3],'a5',repair=0)
run('no-flush',0,[0x83,3],'ea',flush='00')
run('stale-confirm',0,[0x83,3],'ea',repair=0)
run('two-active',0,[0x83,0x83],'e4')
