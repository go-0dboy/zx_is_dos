"""Compare two original CREATE.COM results, and hash entire synthetic media."""
from pathlib import Path
import os, tempfile, subprocess, runpy, json, shutil, struct
r=Path(__file__).resolve().parent
f=runpy.run_path(str(r/'test-gap.py'));rec=f['rec'];pad=f['pad'];ref=f['ref']
oracle=json.loads((r/'format-oracle80.json').read_text())
def meta(blocks):
 h=bytearray.fromhex(oracle['1024']['header'])
 c=bytearray(512)
 root=(blocks+2047)//2048+1
 h[2:13]=b'isdos      '
 struct.pack_into('<H',h,18,blocks);h[20]=root
 h[256:258]=((0xffff<<(16-root-4))&65535).to_bytes(2,'big')
 cat=bytearray.fromhex(oracle['1024']['root'])[:64]
 for i in (12,17,19,47):cat[i]=root
 pos=256*(root%2);c[pos:pos+64]=cat
 if str(blocks) in oracle:
  norm=bytearray.fromhex(oracle[str(blocks)]['header']);norm[2:13]=h[2:13]
  assert h==norm and c==bytearray.fromhex(oracle[str(blocks)]['root']),blocks
 return bytes(h),bytes(c),2307+root//2
def run(name,blocks=1024,*,confirm=1,status='a5',writes=2,seed='',flush='50',slot=2,typ=3,deny=0):
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp)/'work.hdi';rows=[pad,rec(1,1024,1283,'trd'),rec(typ,2307,blocks//2,'isdos')]
  f['create'](p,rows,False);h,c,lba=meta(blocks)
  def put(lba,data):
   with p.open('r+b') as w:w.seek((lba+1)*512);w.write(data)
  if seed in ('root','complete'):put(lba,c)
  if seed in ('header','complete'):put(2307,h)
  if seed=='dirty':put(2309,b'X')
  before=f['sha'](p)
  env={**os.environ,'MFS_TEST_FORMAT':str(slot),'MFS_ACTIVE_BIN':str(r/'active.bin'),'MFS_FLUSH_PROFILE':flush}
  if writes==2 or deny:env.update(MFS_ROOT_ORDER=f'{lba},2307',MFS_DENY_WRITE=str(deny))
  cmd=[r/'gap-run',r/'creator.bin',r/'base-common.bin',p,'0','3','256','isdos',str(confirm),'0','0',str(2307 if writes or deny else 0),r/'helper.bin','0','0',r/'shared.bin']
  q=subprocess.run(cmd,cwd=tmp,env=env,capture_output=True,text=True,timeout=180)
  assert q.returncode==0 and 'STATUS='+status in q.stdout and f'writes={writes} verified={writes}' in q.stdout,(name,q.stdout,q.stderr)
  if writes:
   with p.open('rb') as w:
    if not deny:w.seek(2308*512);assert w.read(512)==h,(name,'header')
    w.seek((lba+1)*512);assert w.read(512)==c,(name,'catalog')
   if name=='blank1024' and os.getenv('MFS_FORMAT_KEEP'):shutil.copyfile(p,os.environ['MFS_FORMAT_KEEP'])
   if not deny and seed not in ('header','complete'):put(2307,bytes(512))
   if seed not in ('root','complete'):put(lba,bytes(512))
  assert before==f['sha'](p),name
  print(name,q.stdout.splitlines()[-1],flush=True)
if __name__=='__main__':
 run('preview',confirm=0,status='a6',writes=0)
 run('blank1024')
 run('blank4096',4096)
 run('blank9216',9216)
 run('no-flush',status='ea',writes=0,flush='00')
 run('pad',slot=0,status='ea',writes=0)
 run('active',typ=0x83,status='ea',writes=0)
 run('dirty',seed='dirty',status='ec',writes=0)
 run('header-only',seed='header',status='ec',writes=0)
 run('resume',seed='root',writes=1)
 run('idempotent',seed='complete',writes=0)
 run('interrupted',writes=1,deny=2,status='e8')
