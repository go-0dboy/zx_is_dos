"""Cylinder alignment on real guest Z80; previews must not modify synthetic HDIs."""
from pathlib import Path
import struct,subprocess,tempfile,runpy,re
r=Path(__file__).resolve().parent
f=runpy.run_path(str(r/'test-gap.py'));rec=f['rec'];pad=f['pad'];ref=f['ref']
def run(name,hds,spt,cyl,rows,status,*,size=256,gap=0,chosen=(0,0),expected=None):
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp)/'disk.hdi';cap=hds*spt*cyl
  h=bytearray(512);struct.pack_into('<6I',h,8,512,cap*512,512,spt,hds,cyl)
  m=bytearray(512);m[450]=0x53;struct.pack_into('<II',m,454,32,((cap-32)//2048)*2048);m[510:]=b'\x55\xaa'
  with p.open('wb') as w:
   w.truncate((cap+1)*512);w.seek(0);w.write(h+m);w.seek(33*512);w.write(b''.join(rows).ljust(1022,b'\0')+b'T\xaa')
  before=f['sha'](p)
  cmd=[r/'gap-run',r/'creator.bin',r/'base-common.bin',p,str(gap),'3',str(size),'test','0','0','0','0',r/'helper.bin',*map(str,chosen),r/'shared.bin']
  q=subprocess.run(cmd,cwd=tmp,capture_output=True,text=True,timeout=30)
  result=re.search(r'STATUS=(\w+) start=(\d+) end=(\d+) writes=(\d+) verified=(\d+)',q.stdout)
  assert q.returncode==0 and result and result[1]==status and result[4]==result[5]=='0',(name,q.stdout,q.stderr)
  if expected is not None:assert (int(result[2]),int(result[3]))==expected,(name,q.stdout)
  assert f['sha'](p)==before
  print(name,q.stdout.strip().replace('\n',' | '),flush=True)
run('append-8x17',8,17,512,[pad,ref],'a6',expected=(2856,3368))
run('gap-8x17',8,17,512,[pad,ref,rec(3,4000,512,'later')],'a6',gap=3,chosen=(2819,4000),expected=(2856,3368))
run('alignment-no-fit',8,17,512,[pad,ref,rec(3,3350,512,'later')],'e4',gap=3,chosen=(2819,3350))
run('max-size',16,32,128,[pad,ref],'a6',size=16382,expected=(3072,35836))
run('size-overflow',16,32,128,[pad,ref],'ea',size=16383)
run('invalid-capacity',1,1,131072,[pad,rec(3,65536,512,'high')],'e4')
run('invalid-heads',17,32,128,[pad,ref],'ea')
run('invalid-spt',8,64,128,[pad,ref],'ea')
