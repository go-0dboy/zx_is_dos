"""Use unmodified Lab14/15 Z80 copy routines on the actual Lab39-created layout."""
from pathlib import Path
import subprocess,os,hashlib,re
r=Path(__file__).resolve().parent
a=r.parent/'stage14';b=r.parent/'stage15'
base=r.parents[2]/'pentagon-nemoide/reference/Pentagon1024zp_CE_MX29F004T.BIN'
original=r/'results/fresh.hdi';hdi=a/'lab39-clone.hdi';trd=b/'lab39-restored.trd'
assert not hdi.exists() and not trd.exists()
subprocess.run(['cp','--sparse=always',str(original),str(hdi)],check=True)
trd.write_bytes((b/'blank.trd').read_bytes())
src=a/'source.trd'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
before=sha(original)
for stage,disk,confirm,name,pattern in [(a,src,1280,'to-mfs',r'WRITE LBA=(\d+)'),(b,trd,1,'from-mfs',r'READ DATA LBA=(\d+)')]:
 q=subprocess.run([str(stage/'copy-run'),str(base),str(stage/'experimental.rom'),str(hdi),str(disk),str(stage/'probe.bin'),'1','0',str(confirm)],cwd=stage,env={**os.environ,'LAB14_WRITE':'YES','LAB15_FDD_WRITE':'YES','BOUND_LO':'1027'},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=300)
 log=q.stdout.decode();(r/'results'/f'{name}.log').write_text(log)
 assert q.returncode==0 and 'status=a5 progress=160' in log and 'VERIFIED_SECTORS=1280' in log,(name,log[-1000:])
 assert [int(x) for x in re.findall(pattern,log)]==list(range(1027,2307))
 print('PASS',name,flush=True)
 if name=='to-mfs':
  changed=sha(hdi)
  with original.open('rb') as f,hdi.open('rb') as g:
   lo=(1027+1)*512
   assert f.read(lo)==g.read(lo)
   assert g.read(655360)==src.read_bytes();f.seek(655360,1)
   while data:=f.read(1024*1024):assert g.read(len(data))==data
 assert sha(original)==before
assert sha(hdi)==changed and trd.read_bytes()==src.read_bytes()
print('PASS byte-exact round trip',sha(trd),flush=True)
