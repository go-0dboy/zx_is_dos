"""Run original ProfROM only against disposable synthetic HDI clones."""
import concurrent.futures, hashlib, struct, subprocess, os, json
from pathlib import Path
r=Path(__file__).resolve().parent
src=r/'ref-init/blank.hdi'; rom=r/'private/ProfRomZS256_v4n.rom'
assert hashlib.sha256(rom.read_bytes()).hexdigest()=='307e1099f34a8ad32bb21dc396d03070e7f2b4b67dbb7c9d24b91801992c6d45'
def rec(t,start,n,name):return bytes([t])+struct.pack('<I',start)+b'\0'+struct.pack('<I',n)+name.encode().ljust(6,b' ')
pad=rec(4,34,990,'pad'); a=rec(3,1024,512,'a');b=rec(3,2307,512,'b')
def root(*xs):return b''.join(xs).ljust(1022,b'\0')+b'T\xaa'
rows=[pad]+[rec(3,1024+i*512,512,f'd{i:02}') for i in range(34)]
dup=rows[:1]+rows[2:33]+rows[32:] # first half shifted, original second retained
cases={'valid':root(pad,a,b),'middle-empty':root(pad,bytes(16),b),'overlap':root(pad,a,rec(3,1200,512,'b')),'unsorted':root(pad,b,a),'duplicate-boundary':root(*dup),'bad-signature':root(pad,a,b)[:-2]+bytes(2),'unknown-type':root(pad,rec(0x77,1024,512,'a'),b)}
keys='E.~.h,p,E,v,E,.,v,v,v,E,.,y,E,.'
def read(p):
 with p.open('rb') as f:f.seek(33*512);return f.read(1024)
def scan(p):return [(i,x.hex()) for i in range(63) if any(x:=p[i*16:i*16+16])]
def run(item):
 name,before=item;d=r/'cases'/name;d.mkdir(parents=True);p=d/'clone.hdi'
 subprocess.run(['cp','--sparse=always',src,p],check=True)
 with p.open('r+b') as f:f.seek(33*512);f.write(before)
 # Separate reference of exact pre-test state (sparse).
 orig=d/'before.hdi';subprocess.run(['cp','--sparse=always',p,orig],check=True)
 with (d/'run.log').open('w') as o,(d/'ata.log').open('w') as e:
  q=subprocess.run([str(r/'reference'),'scorp-keys',str(rom),'0','3000000','screen.ppm',str(p),'0',keys],cwd=d,env={**os.environ,'SC25_MENU':'1','SCORP_NEMO':'1'},stdout=o,stderr=e,timeout=180)
 assert q.returncode==0,(name,q.returncode)
 after=read(p);diff=[]
 with orig.open('rb') as f,p.open('rb') as g:
  off=0
  while x:=f.read(1048576):
   y=g.read(len(x));assert len(x)==len(y)
   if x!=y:diff.extend((off+i)//512-1 for i in range(0,len(x),512) if x[i:i+512]!=y[i:i+512])
   off+=len(x)
 result={'case':name,'exit':q.returncode,'changed_lbas':diff,'writes':[x for x in (d/'ata.log').read_text().splitlines() if 'SC25 ATA WRITE' in x],'before':scan(before),'after':scan(after),'marker_before':before[-2:].hex(),'marker_after':after[-2:].hex()}
 (d/'result.json').write_text(json.dumps(result,indent=2))
 print(name,q.returncode,diff,'writes',len(result['writes']),flush=True)
 orig.unlink();p.unlink()
 return result
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as e:results=list(e.map(run,cases.items()))
 (r/'reference-results.json').write_text(json.dumps(results,indent=2))
