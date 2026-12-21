from pathlib import Path
from PIL import Image,ImageChops
import hashlib,json
r=Path(__file__).resolve().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
expected={
 '../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN':'96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97',
 '../stage11/target.rom':'5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93',
 '../stage19/extended.rom':'b47a98d55563f29ccbb94ffd529ba5ca3bfa0644d64023951fc178d784314272',
 '../stage11/boot.hdi':'826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137',
 '../stage19/fat-fixture/fat-slave.hdi':'d3129cc6ece1f2a475650dd0e50bf8537ce67f4bc50d267c0de62d137e2baf37',
 'padding.rom':'5c75b1f581cac34cee30cf7db8c3ffd87e01e9af15ddc95baf346606f6872737',
 'restore.rom':'3aba03e9891bb28d73cd2cd50b9327f5bed5227a68db4d9bc3e462aaa2ba63c1',
 'combined.rom':'ff4f141205882ffada076007c06cd1b018a25047e511e0ca0f249d5eddaf9297'}
for p,h in expected.items():assert sha(r/p)==h,p
base=(r/'../stage19/extended.rom').read_bytes()
placement=json.loads((r/'fat-placement.json').read_text())
for name,meta in placement.items():
 rom=(r/(name+'.rom')).read_bytes()
 changed={i for a,b in meta['ranges'] for i in range(a,b)}
 if name=='restore':changed.update(range(0x14e,0x151));changed.update(range(0x3f00,0x3f2a))
 assert all(i in changed for i,(a,b) in enumerate(zip(base,rom)) if a!=b)
assert (r/'combined.rom').read_bytes()==(r/'restore.rom').read_bytes()[:16384]+(r/'../stage19/experimental-storage.rom').read_bytes()[16384:]
names=sorted(x.name for x in (r/'baseline').iterdir() if x.is_dir())
res={}
for group in ['padding','restore','combined']:
 total=0;handoff={}
 for name in (['fat32'] if group=='padding' else names):
  a=r/'baseline'/name;b=r/group/name
  s=(b/'run.log').read_text();assert 'ATA_WRITES=0' in s
  assert (b/'rom-coverage.bin').stat().st_size==65536
  if name in ('hdd','manager_then_boot'):assert 'STAGE seen=1 diff=0' in s and all(f'{x} maps to 2' in s for x in 'SQT')
  if name in ('fatall','fat32'):
   n=0 if group=='padding' else 491
   assert f'FAT_RESTORE reads={n} writes={n}' in s
   line=lambda d:next(x for x in (d/'run.log').read_text().splitlines() if x.startswith('FAT_HANDOFF'))
   assert line(a)==line(b)
   ra=(a/'fat-handoff.ram').read_bytes();rb=(b/'fat-handoff.ram').read_bytes()
   assert len(ra)==1048576 and ra==rb
   handoff[name]={'sha256_ram':sha(b/'fat-handoff.ram'),'register_line':line(b),'restore_reads_and_writes_each':n}
  else:assert (a/'run.log').read_bytes()==(b/'run.log').read_bytes(),name
  screens=sorted(x.name for x in a.glob('*.png'));assert screens and screens==sorted(x.name for x in b.glob('*.png'))
  for p in screens:assert ImageChops.difference(Image.open(a/p).convert('RGB'),Image.open(b/p).convert('RGB')).getbbox() is None,(group,name,p)
  total+=len(screens)
 assert total==(4 if group=='padding' else 83),total
 res[group]={'cases':1 if group=='padding' else len(names),'screens_identical':total,'handoff':handoff}
union=bytearray(16384)
for n in names:
 v=(r/'../stage19/baseline2'/n/'rom-coverage.bin').read_bytes()
 for i,x in enumerate(v[:16384]):union[i]|=x
unread=sum(not x for x in union);ff=sum(not x and base[i]==255 for i,x in enumerate(union))
assert (unread,ff)==(692,523)
for a,b in placement['padding']['ranges']:assert not any(union[a:b])
report={'bank0_prior_coverage':{'read_distinct':16384-unread,'unread':unread,'unread_ff':ff},'capacity_bytes':{'padding':504,'restore_net':953,'rom2':4352,'combined_tested_storage':5305,'rom2_manager_size':3517,'remaining_candidate_space':1788},'regression':res,'file_hashes':expected}
(r/'results.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
