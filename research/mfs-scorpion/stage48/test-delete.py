from pathlib import Path
import os,subprocess,concurrent.futures,struct
r=Path(__file__).resolve().parent
d=r/'results';d.mkdir()
base=r.parents[2]/'pentagon-nemoide/reference/Pentagon1024zp_CE_MX29F004T.BIN';rom=r.parent/'stage11/target.rom'
disk=r/'MFS-Pentagon-Lab-48-delete.trd'
source=r.parent/'stage41/readback-results/readback.hdi'
cases=['manage-rename','manage-cancel','manage-delete','manage-middle','manage-pad','manage-duplicate','manage-stale','manage-stale-delete','manage-cross','manage-second','manage-last63']
def run(mode):
 cwd=d/mode;cwd.mkdir();p=cwd/'drive.hdi'
 subprocess.run(['cp','--sparse=always',str(source),str(p)],check=True)
 with source.open('rb') as f:f.seek(33*512);table=bytearray(f.read(1024))
 if mode in ('manage-cross','manage-second','manage-last63'):
  # Full table of 63 sorted descriptors, no overlap, unique names, inside MFS.
  for i in range(3,63):
   start=2819+(i-3)*512
   rec=bytes([3])+struct.pack('<I',start)+b'\0'+struct.pack('<I',512)+f'x{i:05}'.encode()
   assert len(rec)==16;table[i*16:i*16+16]=rec
  with p.open('r+b') as f:f.seek(33*512);f.write(table)
 expected=table[:]
 if mode=='manage-rename':expected[26:32]=b'games '
 if mode in ('manage-stale','manage-stale-delete'):expected[26]=ord('x')
 slot={'manage-delete':2,'manage-middle':1,'manage-cross':31,'manage-second':32,'manage-last63':62}.get(mode)
 if slot is not None:expected[slot*16:1008]=table[(slot+1)*16:1008]+bytes(16)
 q=subprocess.run([str(r/'boot'),str(base),str(rom),str(disk),str(p),mode],cwd=cwd,env={**os.environ,'LAB38_WRITE':'YES'},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=240)
 log=q.stdout.decode();(cwd/'run.log').write_text(log)
 assert q.returncode==0,(mode,log[-1500:])
 with source.open('rb') as f,p.open('rb') as g:
  offset=0
  while data:=f.read(1024*1024):
   a=bytearray(data)
   if offset==0:a[33*512:35*512]=expected
   assert g.read(len(data))==a,(mode,offset)
   offset+=len(data)
 p.unlink()
 print(mode,log.splitlines()[-1],flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as e:list(e.map(run,cases))
