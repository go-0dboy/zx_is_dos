"""Read-only Z80 preflight: malformed fixture and full-image invariance tests."""
from pathlib import Path
import os, tempfile, subprocess, runpy
r=Path(__file__).resolve().parent
f=runpy.run_path(str(r/'test-gap.py')); create=f['create']; rec=f['rec']; pad=f['pad']; sha=f['sha']
a=rec(3,1024,512,'a'); b=rec(3,2048,512,'b')
many=[pad]+[rec(3,1024+i*512,512,f'd{i:02}') for i in range(33)]
cases=[
 ('valid',[pad,a,b],None,'a6'),
 ('middle-empty',[pad,bytes(16),b],None,'e4'),
 ('overlap',[pad,a,rec(3,1200,512,'b')],None,'e4'),
 ('unsorted',[pad,b,a],None,'e4'),
 ('duplicate-boundary',many[:32]+[many[31]]+many[32:],None,'e4'),
 ('bad-signature',[pad,a,b],bytes(2),'e5'),
 ('zero-root',[],bytes(2),'e5'),
 ('unknown-type',[pad,rec(9,1024,512,'bad')],None,'e4'),
 ('full-root',[pad]+[rec(3,1024+i*512,512,f'd{i:02}') for i in range(62)],None,'a6'),
]
with tempfile.TemporaryDirectory() as tmp:
 for name,records,marker,expected in cases:
  d=Path(tmp)/name;d.mkdir();p=d/'work.hdi';create(p,records)
  if marker is not None:
   with p.open('r+b') as out:out.seek(35*512-2);out.write(marker)
  before=sha(p)
  cmd=[str(r/'gap-run'),str(r/'creator.bin'),str(r/'base-common.bin'),str(p),'0','0','0','','1','0','0','0',str(r/'helper.bin'),'0','0',str(r/'shared.bin')]
  q=subprocess.run(cmd,cwd=d,env={**os.environ,'MFS_TEST_RECALC':'1'},capture_output=True,text=True,timeout=30)
  assert q.returncode==0 and 'STATUS='+expected in q.stdout and 'writes=0 verified=0' in q.stdout,(name,q.stdout,q.stderr)
  assert sha(p)==before,name
  print(name,expected,'no writes; full image identical',flush=True)
  p.unlink()
