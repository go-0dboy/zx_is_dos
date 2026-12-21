"""Full comparison of emulator HDI clones (512-byte header before LBA0)."""
from pathlib import Path
import hashlib,struct,json,re
r=Path(__file__).resolve().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def get(p,lba,n=1):
 with p.open('rb') as f:f.seek((lba+1)*512);return f.read(n*512)
def diff(a,b):
 out=[]
 with a.open('rb') as f,b.open('rb') as g:
  i=-1
  while True:
   x,y=f.read(512*1024),g.read(512*1024);assert len(x)==len(y)
   if not x:break
   if x!=y:
    for j in range(0,len(x),512):
     if x[j:j+512]!=y[j:j+512]:out.append(i+j//512)
   i+=len(x)//512
 return out
base=r/'../stage14/reproduced/disk02.hdi'
refc=r/'reference/collection.hdi';refi=r/'reference/isdos.hdi'
natc=r/'native/collection.hdi';nati=r/'native/isdos.hdi'
nativecopy=r/'../stage14/lab16-native-newdisk.hdi'
refcopy=r/'../stage14/lab16-reference-newdisk.hdi'
checks=[(base,refc,[32,35844,35845]),(refc,refi,[32]),(base,natc,[32,35844,35845]),(natc,nati,[32]),(refc,natc,[35844]),(refi,nati,[35844]),(refi,refcopy,[])]
result={'comparisons':[],'sha256':{}}
for a,b,expected in checks:
 actual=diff(a,b);assert actual==expected,(a,b,actual)
 result['comparisons'].append([str(a.relative_to(r) if a.is_relative_to(r) else a.name),str(b.relative_to(r) if b.is_relative_to(r) else b.name),actual])
for p in (refi,nati):
 assert get(p,38408,2048)==bytes(2048*512)
 assert get(p,35846,2562)==bytes(2562*512)
 assert get(p,32)[48:64]==bytes.fromhex('01048c000000040a00006c6162313620')
 assert get(p,32)[64:80]==bytes.fromhex('03089600000000080000746573743136')
child1=get(refi,35844,2);child2=get(nati,35844,2)
assert child1[:32]==child2[:32] and child1[64:]==child2[64:]
assert child2[32:64]==bytes(32)
result['reference_child_slots_2_3']=child1[32:64].hex()
result['child_exact_different_offsets']=[i for i in range(1024) if child1[i]!=child2[i]]
assert get(nativecopy,35847,1280)==(r/'../stage14/source.trd').read_bytes()
d=diff(nati,nativecopy);assert set(d)<=set(range(35847,37127))
result['native_copy_changed_sectors']=len(d)
result['native_copy_range_exclusive']=[35847,37127]
assert (r/'reference/list/current.png').read_bytes()==(r/'native/list/current.png').read_bytes()
result['screens_identical']=True
for n,p in [('base',base),('reference_collection',refc),('reference_isdos',refi),('native_collection',natc),('native_isdos',nati),('native_copy',nativecopy),('reference_copy',refcopy),('original_rom',r/'reference/ProfRomZS256_v4n.rom'),('pentagon_original',r/'../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN'),('pentagon_current',r/'../stage11/target.rom'),('source_trd',r/'../stage14/source.trd')]:result['sha256'][n]=sha(p)
assert result['sha256']['base']=='beded5a7844d16afce418a45f440f2eef36a60c6a4711e2028a3c91fbb132e7e'
assert result['sha256']['pentagon_original']=='96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97'
assert result['sha256']['pentagon_current']=='5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93'
assert result['sha256']['native_isdos']=='5c71350c6c48673b2422fd7c1c3abeaa6e1e0328d2a752562a3265f7209dd87a'
e=r/'sectors';e.mkdir(exist_ok=True)
for nm,p in [('base',base),('reference_collection',refc),('reference_isdos',refi),('native_collection',natc),('native_isdos',nati),('native_copy',nativecopy)]:
 for lba,n in [(0,1),(2,1),(32,2),(35844,2),(35846,1),(37127,1),(38408,1)]:
  (e/f'{nm}-LBA{lba}-n{n}.bin').write_bytes(get(p,lba,n))
(r/'evidence.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
