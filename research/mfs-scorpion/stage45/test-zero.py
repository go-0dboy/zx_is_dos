from pathlib import Path
import os,subprocess,struct,hashlib,concurrent.futures
r=Path(__file__).resolve().parent
d=r/'zero-results';d.mkdir()
base=r.parents[2]/'pentagon-nemoide/reference/Pentagon1024zp_CE_MX29F004T.BIN';rom=r.parent/'stage11/target.rom'
disk=r/'MFS-Pentagon-Lab-45-overlay.trd'
source=r.parent/'stage38/boot-results/init-confirm/drive.hdi'
def run(mode):
 cwd=d/mode;cwd.mkdir();p=cwd/'drive.hdi';p.write_bytes(source.read_bytes());
 if mode=='create-zero':
  with p.open('r+b') as f:f.seek(512);f.write(bytes(512))
 q=subprocess.run([str(r/'boot'),str(base),str(rom),str(disk),str(p),mode],cwd=cwd,env={**os.environ,'LAB38_WRITE':'YES'},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=240)
 log=q.stdout.decode();(cwd/'run.log').write_text(log)
 assert q.returncode==0,(mode,log[-1500:])
 expected=bytearray(source.read_bytes())
 if mode in ('create-flow','create-zero'):
  def record(t,start,length,name):return bytes([t])+struct.pack('<I',start)+b'\0'+struct.pack('<I',length)+name.encode().ljust(6,b' ')
  for lba,b in [(32,record(4,34,990,'pad')+record(1,1024,1283,'trd')+record(3,2307,512,'isdos')),(33,bytes(510)+b'T\xaa'),(1024,record(1,1026,1281,'Disk01')),(1025,bytes(508)+b'TRT\xaa')]:
   off=(lba+1)*512;expected[off:off+len(b)]=b
 assert p.read_bytes()==expected
 print(mode,log.splitlines()[-1],flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as e:list(e.map(run,['create-zero']))
