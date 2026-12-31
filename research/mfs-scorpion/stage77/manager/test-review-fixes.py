"""Review reproductions: real Z80 in direct harness, only synthetic HDIs."""
from pathlib import Path
import struct,subprocess,tempfile,os,runpy,re
r=Path(__file__).resolve().parent
f=runpy.run_path(str(r/'test-gap.py'));rec=f['rec'];pad=f['pad']; ref=f['ref']
def run(name,root_lba,rows,expected,*,env=None,confirm=False,write=0,typ=3,gap=0,lo=0,high=0,expected_range=(0,0)):
 with tempfile.TemporaryDirectory() as d:
  p=Path(d)/'work.hdi';cap=51200
  h=bytearray(512);struct.pack_into('<6I',h,8,512,cap*512,512,32,16,100)
  m=bytearray(512);m[450]=0x53;struct.pack_into('<II',m,454,root_lba,((cap-root_lba)//2048)*2048);m[510:]=b'\x55\xaa'
  root=(b''.join(rows).ljust(1022,b'\0')+b'T\xaa') if rows else bytes(1024)
  with p.open('wb') as w:w.truncate((cap+1)*512);w.seek(0);w.write(h+m);w.seek((root_lba+1)*512);w.write(root)
  before=f['sha'](p)
  cmd=[str(r/'gap-run'),str(r/'creator.bin'),str(r/'base-common.bin'),str(p),str(gap),str(typ),'256','test',str(int(confirm)),*map(str,expected_range),str(write),str(r/'helper.bin'),str(lo),str(high),str(r/'shared.bin')]
  q=subprocess.run(cmd,cwd=d,capture_output=True,text=True,timeout=30,env={**os.environ,**(env or {})})
  assert q.returncode==0 and f'STATUS={expected}' in q.stdout,(name,q.stdout,q.stderr)
  if not write:assert f['sha'](p)==before,'unexpected write'
  print(name,q.stdout.strip().replace('\n',' | '),flush=True)
  return q.stdout
for start in (32,63,288,319):
 run('fresh-'+str(start),start,[],'a6' if start in (32,63) else 'e4')
run('large-sector',32,[pad,ref],'e1',env={'MFS_SECTOR_PROFILE':'50'})
run('legacy-sector',32,[pad,ref],'a6',env={'MFS_SECTOR_PROFILE':'10'})
kwargs=dict(confirm=True,write=32,gap=3,lo=1024,high=2307,expected_range=(1024,1536))
out=run('invalid-final-status',32,[pad,ref],'e8',env={'MFS_STATUS00':'1'},**kwargs)
assert 'INJECT FINAL STATUS 00' in out and 'verified=0' in out
out=run('single-flush',32,[pad,ref],'a5',env={'MFS_FLUSH_PROFILE':'50'},**kwargs)
assert 'FLUSH issued=1 durable=1' in out
out=run('single-flush-error',32,[pad,ref],'e8',env={'MFS_FLUSH_PROFILE':'50','MFS_DENY_FLUSH':'1'},**kwargs)
assert 'FLUSH issued=1 durable=0' in out
