from pathlib import Path
import os,subprocess,struct,hashlib,concurrent.futures
r=Path(__file__).resolve().parent
d=r/'boot-results';d.mkdir()
base=r.parents[2]/'pentagon-nemoide/reference/Pentagon1024zp_CE_MX29F004T.BIN'
rom=r.parent/'stage11/target.rom'
disk=r/'MFS-Pentagon-Lab-38-init.trd'
def run(mode):
 cwd=d/mode;cwd.mkdir();p=cwd/'drive.hdi'
 cap=64*16*32;hdr=struct.pack('<8I',0,0,512,cap*512,512,32,16,64).ljust(512,b'\0')
 with p.open('xb') as f:
  f.write(hdr);f.truncate(512+cap*512)
  if mode=='init-dirty':f.seek(512*33);f.write(b'KEEP!')
 q=subprocess.run([str(r/'boot'),str(base),str(rom),str(disk),str(p),mode],cwd=cwd,env={**os.environ,'LAB38_WRITE':'YES'},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=120)
 log=q.stdout.decode();(cwd/'run.log').write_text(log)
 assert q.returncode==0,(mode,log)
 with p.open('rb') as f:
  assert f.read(512)==hdr
  expected=bytearray(cap*512)
  if mode=='init-confirm':
   original=r.parent/'stage37/private/ref-64-16-32/blank.hdi'
   with original.open('rb') as g:g.seek(512);expected[:512]=g.read(512)
  elif mode=='init-dirty':expected[32*512:32*512+5]=b'KEEP!'
  assert f.read()==expected
 print(mode,log.splitlines()[-1],flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as e:list(e.map(run,['init-confirm','init-cancel','init-dirty']))
