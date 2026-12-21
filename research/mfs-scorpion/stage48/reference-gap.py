"""Reproduce the original ProfROM gap allocation and Recalc on independent HDI clones."""
from pathlib import Path
import hashlib,subprocess,os,json
r=Path(__file__).resolve().parent
src=r.parent/'stage47/reference-delete/clone.hdi'
rom=r.parent/'stage25/private/ProfRomZS256_v4n.rom'
tool=r.parent/'stage36/reference'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(rom)=='307e1099f34a8ad32bb21dc396d03070e7f2b4b67dbb7c9d24b91801992c6d45'
before=sha(src);cases={}
for name,keys in [
 ('hole','E.~.h,p,E,v,E,E,.'),
 ('reuse','E.~.h,p,E,v,E,E,.,v,v,E,.,v,v,E,n,e,w,E,B,B,B,B,B,2,5,6,E,.'),
 ('recalc','E.~.h,p,E,v,E,.,v,v,v,E,.'),
 ('recalc-confirm','E.~.h,p,E,v,E,.,v,v,v,E,.,y,E,.')]:
 d=r/('reference-'+name);p=d/'clone.hdi'
 if not os.environ.get('LAB48_ANALYZE_ONLY'):
  d.mkdir()
  subprocess.run(['cp','--sparse=always',str(src),str(p)],check=True)
  with (d/'run.log').open('wb') as o,(d/'ata.log').open('wb') as e:
   subprocess.run([str(tool),'scorp-keys',str(rom),'0','3000000','screen.ppm',str(p),'0',keys],cwd=d,env={**os.environ,'SC25_MENU':'1','SCORP_NEMO':'1'},stdout=o,stderr=e,check=True,timeout=120)
 diff=[];offset=0
 with src.open('rb') as f,p.open('rb') as g:
  while a:=f.read(1024*1024):
   b=g.read(len(a));assert len(a)==len(b)
   if a!=b:diff.extend((offset+i)//512-1 for i in range(0,len(a),512) if a[i:i+512]!=b[i:i+512])
   offset+=len(a)
 with p.open('rb') as f:f.seek(33*512);t=f.read(1024)
 cases[name]={'changed_lbas':diff,'sha256':sha(p),'first_records':[t[i:i+16].hex() for i in range(0,64,16)],'writes_trace':[line for line in (d/'ata.log').read_text().splitlines() if 'SC25 ATA WRITE' in line]}
assert sha(src)==before
assert cases['hole']['changed_lbas']==cases['recalc']['changed_lbas']==cases['recalc-confirm']['changed_lbas']==[]
assert cases['reuse']['changed_lbas']==[32]
old=cases['hole']['first_records'];new=cases['reuse']['first_records']
assert new==[old[0],'030004000000000200006e6577202020',old[1],old[2]]
with src.open('rb') as f:f.seek(1025*512);b=f.read(512*512)
result={'source_sha256':before,'cases':cases,'reused_payload':{'lba_start':1024,'sector_count':512,'nonzero_bytes':sum(x!=0 for x in b),'sha256':hashlib.sha256(b).hexdigest()}}
(r/'reference-result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
