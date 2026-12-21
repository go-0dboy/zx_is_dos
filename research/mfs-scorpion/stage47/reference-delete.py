"""Original ProfROM comparison on independent local clones only."""
from pathlib import Path
import hashlib,subprocess,os,json
r=Path(__file__).resolve().parent
src=r.parent/'stage41/readback-results/readback.hdi'
rom=r.parent/'stage25/private/ProfRomZS256_v4n.rom'
tool=r.parent/'stage36/reference'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(rom)=='307e1099f34a8ad32bb21dc396d03070e7f2b4b67dbb7c9d24b91801992c6d45'
before=sha(src);cases={}
for name,keys in [('reference-preview2','E.~.h,p,E,v,E,E,.'),('reference-delete','E.~.h,p,E,v,E,E,.,v,v,E,.,E,.,y,E,.')]:
 d=r/name;d.mkdir()
 p=d/'clone.hdi';subprocess.run(['cp','--sparse=always',str(src),str(p)],check=True)
 with (d/'run.log').open('wb') as o,(d/'ata.log').open('wb') as e:
  subprocess.run([str(tool),'scorp-keys',str(rom),'0','3000000','screen.ppm',str(p),'0',keys],cwd=d,env={**os.environ,'SC25_MENU':'1','SCORP_NEMO':'1'},stdout=o,stderr=e,check=True,timeout=120)
 diff=[];offset=0
 with src.open('rb') as f,p.open('rb') as g:
  while a:=f.read(1024*1024):
   b=g.read(len(a));assert len(a)==len(b)
   if a!=b:diff.extend((offset+i)//512-1 for i in range(0,len(a),512) if a[i:i+512]!=b[i:i+512])
   offset+=len(a)
 cases[name]={'changed_lbas':diff,'sha256':sha(p)}
assert sha(src)==before
with (r/'reference-delete/clone.hdi').open('rb') as f:f.seek(33*512);root=f.read(512)
with src.open('rb') as f:f.seek(33*512);old=f.read(512)
assert root==old[:16]+old[32:48]+bytes(16)+old[48:]
assert cases['reference-delete']['changed_lbas']==[2,32,58]
assert cases['reference-preview2']['changed_lbas']==[2,58]
result={'source_sha256':before,'cases':cases,'before':[old[i:i+16].hex() for i in range(0,48,16)],'after':[root[i:i+16].hex() for i in range(0,48,16)],'writes_trace':[line for line in (r/'reference-delete/ata.log').read_text().splitlines() if 'SC25 ATA WRITE' in line]}
(r/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
