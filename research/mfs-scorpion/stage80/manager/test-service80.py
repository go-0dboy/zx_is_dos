"""Reserved MOA LBA58 must not be a writable MFS index/payload."""
from pathlib import Path
import os,tempfile,subprocess,runpy,struct
r=Path(__file__).resolve().parent
f=runpy.run_path(str(r/'test-gap.py')); rec=f['rec']; pad=f['pad']
for name,root_lba,rows in [('root-57',57,[rec(4,59,965,'pad')]),('root-58',58,[rec(4,60,964,'pad')]),('payload-58',32,[rec(1,34,1283,'bad')]),('valid',32,[pad,rec(3,1024,512,'data')])]:
 with tempfile.TemporaryDirectory() as d:
  p=Path(d)/'disk.hdi';table=f['create'](p,rows,False)
  if root_lba!=32:
   with p.open('r+b') as w:
    w.seek(512+454);w.write(struct.pack('<I',root_lba));w.seek((root_lba+1)*512);w.write(table)
  before=f['sha'](p)
  modes=['recalc'] if name=='valid' else ['recalc','copy']
  for mode in modes:
   env={**os.environ,'MFS_TEST_RECALC' if mode=='recalc' else 'MFS_TEST_COPY_PREFLIGHT':'1'}
   cmd=[r/'gap-run',r/('creator.bin' if mode=='recalc' else 'copy.bin'),r/'base-common.bin',p,'0','0','0','','0','0','0','0',r/'helper.bin','0','0',r/'shared.bin']
   q=subprocess.run(cmd,cwd=d,env=env,capture_output=True,text=True,timeout=40)
   expected='a6' if name=='valid' else 'e4'
   assert q.returncode==0 and 'STATUS='+expected in q.stdout and 'writes=0' in q.stdout,(name,mode,q.stdout,q.stderr)
   assert f['sha'](p)==before
   print(name,mode,q.stdout.splitlines()[-1],flush=True)
