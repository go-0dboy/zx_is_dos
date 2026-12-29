"""Reproduce the blank MFS fixture using original ProfROM on a fresh HDI."""
from pathlib import Path
import hashlib, os, struct, subprocess
r=Path(__file__).resolve().parent
rom=r/'private/ProfRomZS256_v4n.rom'
assert hashlib.file_digest(rom.open('rb'),'sha256').hexdigest()=='307e1099f34a8ad32bb21dc396d03070e7f2b4b67dbb7c9d24b91801992c6d45'
d=r/'ref-init';d.mkdir()
p=d/'blank.hdi';h=bytearray(512);cap=980*16*32
struct.pack_into('<6I',h,8,512,cap*512,512,32,16,980)
with p.open('xb') as f:f.write(h);f.truncate((cap+1)*512)
keys='E.~.h,p,E,v,E,v,E,y,E,E,v,E,v,v,v,E,E,v,E,v,v,v,E,p,a,d,E,B,B,B,B,B,4,9,5,E,.'
with (d/'run.log').open('w') as o,(d/'ata.log').open('w') as e:
 subprocess.run([str(r/'reference'),'scorp-keys',str(rom),'0','3000000','screen.ppm',str(p),'0',keys],cwd=d,env={**os.environ,'SC25_MENU':'1','SCORP_NEMO':'1'},stdout=o,stderr=e,timeout=180,check=True)
with p.open('rb') as f:
 f.seek(33*512);root=f.read(1024)
assert root[:16].hex()=='042200000000de030000706164202020'
assert root[-2:]==b'T\xaa'
