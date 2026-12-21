from pathlib import Path
import os,subprocess,concurrent.futures,hashlib
r=Path(__file__).resolve().parent
d=r/'results';d.mkdir()
base=r.parents[2]/'pentagon-nemoide/reference/Pentagon1024zp_CE_MX29F004T.BIN';rom=r.parent/'stage11/target.rom'
disk=r/'MFS-Pentagon-Lab-45-overlay.trd'
source=r.parent/'stage41/readback-results/readback.hdi'
cases={'manage-rename':(33*512+16+10,b'games '),'manage-cancel':None,'manage-delete':(33*512+32,bytes(16)),'manage-middle':None,'manage-pad':None,'manage-duplicate':None,'manage-stale':(33*512+16+10,b'x')}
def run(case):
 mode,patch=case;cwd=d/mode;cwd.mkdir();p=cwd/'drive.hdi'
 subprocess.run(['cp','--sparse=always',str(source),str(p)],check=True)
 q=subprocess.run([str(r/'boot'),str(base),str(rom),str(disk),str(p),mode],cwd=cwd,env={**os.environ,'LAB38_WRITE':'YES'},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=240)
 log=q.stdout.decode();(cwd/'run.log').write_text(log)
 assert q.returncode==0,(mode,log[-1500:])
 with source.open('rb') as f,p.open('rb') as g:
  offset=0
  while data:=f.read(1024*1024):
   expected=bytearray(data)
   if patch and offset==0:
    pos,b=patch;expected[pos:pos+len(b)]=b
   assert g.read(len(data))==expected,(mode,offset)
   offset+=len(data)
 p.unlink()
 print(mode,log.splitlines()[-1],flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as e:list(e.map(run,cases.items()))
