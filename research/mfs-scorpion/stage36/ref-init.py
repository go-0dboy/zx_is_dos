"""Trace original ProfROM MFS creation on new, sparse, disposable zero HDIs."""
from pathlib import Path
import subprocess,struct,os,hashlib
r=Path(__file__).resolve().parent
s=(r.parent/'stage25/scorp-observer.c').read_text()
a='if(lba!=2||d->reg.count!=1||(d->reg.head&HDF_DRV)||val!=0x30)exit(86);'
assert s.count(a)==1
s=s.replace(a,'if(lba>127||d->reg.count!=1||(d->reg.head&HDF_DRV)||val!=0x30)exit(86);')
(r/'reference.c').write_text(s)
root=r.parent/'stage4';src=root/'Xpeccy-0.6.20260820/src/libxpeccy'
subprocess.run(['gcc','-std=gnu99','-O1','-DWORDS_LITTLE_ENDIAN','-DHAVEZLIB','-I'+str(src),'-I'+str(src.parent),'-c',str(r/'reference.c'),'-o',str(r/'reference.o')],check=True)
subprocess.run(['gcc','-o',str(r/'reference'),str(r/'reference.o'),*[str(p) for p in (root/'headless/obj').glob('*.o') if p.name!='run.c.o'],'-lm','-ldl','-lz'],check=True)
orig=r.parent/'stage25/private/ProfRomZS256_v4n.rom'
assert hashlib.sha256(orig.read_bytes()).hexdigest()=='307e1099f34a8ad32bb21dc396d03070e7f2b4b67dbb7c9d24b91801992c6d45'
short='E.~.h,p,E,v,E,v,E,y,E'
# Known Lab07 sequence stopped after creation of its first local descriptor.
first=short+',E,v,E,v,v,v,E,E,v,E,v,v,v,E,p,a,d,E,B,B,B,B,B,4,9,5,E,.'
for name,cylinders,keys in [('ref-512',512,short),('ref-980',980,short),('ref-first',980,first)]:
 d=r/name
 if d.exists():raise SystemExit(f'Use a fresh output directory: {d.name}')
 d.mkdir()
 p=d/'blank.hdi'
 with p.open('xb') as f:
  f.write(struct.pack('<8I',0,0,512,cylinders*16*32*512,512,32,16,cylinders))
  f.truncate(512+cylinders*16*32*512)
 with (d/'run.log').open('wb') as o,(d/'ata.log').open('wb') as e:
  q=subprocess.run([str(r/'reference'),'scorp-keys',str(orig),'0','3000000','screen.ppm',str(p),'0',keys],cwd=d,env={**os.environ,'SC25_MENU':'1','SCORP_NEMO':'1'},stdout=o,stderr=e,timeout=60)
 print(cylinders,q.returncode,flush=True)
 assert q.returncode==0
 with p.open('rb') as f:
  f.seek(512)
  for lba in range(128):
   s=f.read(512)
   if any(s):print(f'LBA={lba} changed={sum(x!=0 for x in s)} head={s[:32].hex()} tail={s[-4:].hex()}')
