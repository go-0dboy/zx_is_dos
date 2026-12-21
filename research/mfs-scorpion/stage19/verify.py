from pathlib import Path
from PIL import Image,ImageChops
import hashlib,json,re
r=Path(__file__).resolve().parent
def sha(f):
 with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
for f,d in [('extended.rom','b47a98d55563f29ccbb94ffd529ba5ca3bfa0644d64023951fc178d784314272'),('experimental-storage.rom','6b1e42e6ba6c532e0fe24b1a95addbe3c84ad8e21560c1e73ac2d292179ff48e'),('../stage11/target.rom','5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93'),('../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN','96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97'),('../stage11/boot.hdi','826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137')]:assert sha(r/f)==d,f
base=(r/'extended.rom').read_bytes();new=(r/'experimental-storage.rom').read_bytes();m=(r/'../stage18/manager.bin').read_bytes();assert new[:0x8600]==base[:0x8600] and new[0x9700:]==base[0x9700:];assert new[0x8600:0x8600+len(m)]==m
names=['menu','fatall','hdd','no_hdd','trdos','basic48','manager','manager_then_boot','manager_then_trdos','manager_then_basic','fat32']
res={};union=bytearray(16384);total=0
for n in names:
 a=r/'baseline2'/n;b=r/'candidate'/n
 s=(b/'run.log').read_text();assert 'ATA_WRITES=0' in s and (a/'run.log').read_bytes()==(b/'run.log').read_bytes()
 v=(a/'rom-coverage.bin').read_bytes();assert len(v)==65536 and v==(b/'rom-coverage.bin').read_bytes()
 assert not any(v[0x8600:0x9700])
 for i,x in enumerate(v[32768:49152]):union[i]|=x
 if n in ('hdd','manager_then_boot'):assert 'STAGE seen=1 diff=0' in s and all(f'{x} maps to 2' in s for x in 'SQT')
 screens=sorted(x.name for x in b.glob('*.png'));assert screens and screens==sorted(x.name for x in a.glob('*.png'))
 for p in screens:assert ImageChops.difference(Image.open(a/p),Image.open(b/p)).getbbox() is None,(n,p)
 total+=len(screens);res[n]={'screens':len(screens),'rom2_distinct_read_bytes':sum(bool(x) for x in v[32768:49152]),'candidate_reads':0,'logs_identical':True,'coverage_identical':True}
assert total==81,total
# test FAT32 full image was unchanged
assert sha(r/'fat-fixture/fat-slave.hdi')==(r/'fat-fixture/before.sha256').read_text().split()[0]
gaps=[];start=None
for i,x in enumerate(union+bytes([1])):
 if not x and start is None:start=i
 if x and start is not None:
  if i-start>=256:gaps.append([start,i-1,i-start])
  start=None
assert [0x5ac,0x1706,4443] in gaps
refs=[]
for l in (r/'bank2.dis').read_text().splitlines():
 k=re.match(r'([0-9a-f]{4}) (call|jp) (?:[a-z]+,)?#([0-9a-fA-F]{4})$',l)
 if k and not 0x600<=int(k[1],16)<0x1700 and 0x600<=int(k[3],16)<0x1700:refs.append(l)
(r/'direct-refs.txt').write_text('\n'.join(refs)+'\n')
report={'cases':res,'screens_identical':total,'bank2_union_read_distinct':sum(bool(x) for x in union),'unused_gaps_at_least_256':gaps,'candidate_rom2_range':[0x600,0x1700],'stored_bytes':3517,'test_filler_bytes':835,'direct_reference_candidates':len(refs)}
(r/'results.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
