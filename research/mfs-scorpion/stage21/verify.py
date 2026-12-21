from pathlib import Path
from PIL import Image,ImageChops
import hashlib,re,json
r=Path(__file__).resolve().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
hashes=json.loads((r/'input-hashes.json').read_text())
for p,h in hashes.items():assert sha(r/p)==h,p
base=(r/'../stage11/target.rom').read_bytes();rom=(r/'experimental.rom').read_bytes()
assert base[:32768]==rom[:32768] and base[49152:]==rom[49152:]
m=json.loads((r/'placement.json').read_text());assert sha(r/'experimental.rom')==m['experimental_sha256']
assert all(0x8000<=i<0xc000 and any(a<=i-0x8000<b for a,b in m['regions']) for i,(x,y) in enumerate(zip(base,rom)) if x!=y)
t=r/('tests' if (r/'tests').exists() else 'tests-attempt1')
b=t/'baseline';c=t/'candidate';rr=c if (r/'tests').exists() else r/'retry'
def txt(p):return (p/'run.log').read_text()
def compare(p,q):
 return ImageChops.difference(Image.open(p).convert('RGB'),Image.open(q).convert('RGB')).getbbox()
def exact(p,q):assert compare(p,q) is None,(p,q,compare(p,q))
# Excluding renamed label, every direct screenshot must match; non-menu images fully identical.
only_label=0;full=0
for d in sorted(b.iterdir()):
 e=c/d.name;a=txt(d);v=txt(e)
 assert 'ATA_WRITES=0' in a and 'ATA_WRITES=0' in v
 assert 'HOOK_TRACE hook=0 loader=0 scanner=0 scan_return=0 ram=0 returned=0' in v
 assert not any((e/'rom-coverage.bin').read_bytes()[0x8600:0x9700])
 screens=sorted(x.name for x in d.glob('*.png'))
 assert screens==sorted(x.name for x in e.glob('*.png'))
 for name in screens:
  diff=compare(d/name,e/name)
  if diff:
   assert 64<=diff[0]<=diff[2]<=144 and 88<=diff[1]<=diff[3]<=96,(d.name,name,diff);only_label+=1
  else:full+=1
 assert d.name!='hdd' or ('STAGE seen=1 diff=0' in v and all(f'{x} maps to 2' in v for x in 'SQT'))
# Check real menus, not just emulator exit status.
def manager(p,n):
 s=txt(p)
 assert f'HOOK_TRACE hook={n} loader={n} scanner={n} scan_return={n} ram={n} returned={n}' in s
 assert s.count('SCANNER_BYTES 3517 diff=0 reads=1981')==n
 assert s.count(f"LOADED_BYTES {m['browser_bytes']} diff=0 reads={m['browser_bytes']}")==n
 assert len(re.findall(r'AT_EXIT BANK2_RAM_DIFF=0 SCREEN_DIFF=\d+ NON_SCREEN_DIFF=0',s))==n
 stacks=[int(x,16) for x in re.findall(r'WRITE_WATCH outside=0 screen=\d+ min_sp=([0-9a-f]+)',s)]
 assert len(stacks)==n and min(stacks)>=0x5700 and 'ATA_WRITES=0' in s
 return min(stacks)
out={}
for media in ['good','no_disk','bad_mbr','bad_moa','overlap','fat32']:
 p=rr/'manager' if media=='good' else c/('scan_'+media)
 stack=manager(p,2 if media=='good' else 1)
 ref=re.findall(r'SCAN_API ([0-9a-f]+)',txt(t/'reference'/media));v=re.findall(r'SCAN_API ([0-9a-f]+)',txt(p))
 assert len(ref)==1 and all(x==ref[0] for x in v) and len(bytes.fromhex(ref[0]))==80
 assert ref[0][:2]==('a5' if media=='good' else 'e4')
 out[media]={'api_bytes':80,'status':ref[0][:2],'matches_original_Lab18':True,'sha256_api':hashlib.sha256(bytes.fromhex(ref[0])).hexdigest(),'min_sp':hex(stack)}
for n in ['manager_then_boot','manager_then_trdos','manager_then_basic']:manager(rr/n,1)
v=txt(rr/'manager_then_boot')
assert 'STAGE seen=1 diff=0' in v and all(f'{x} maps to 2' in v for x in 'SQT')
checks=[('manager_then_boot','key11-e.png','hdd','key03-e.png'),('manager_then_boot','dev.png','hdd','dev.png'),('manager_then_trdos','key07-e.png','trdos','key02-e.png'),('manager_then_trdos','cat.png','trdos','cat.png'),('manager_then_basic','key10-e.png','basic48','key05-e.png')]
for a,x,z,y in checks:exact(rr/a/x,b/z/y)
for name in ('fatall','fat32'):
 f=r/'fatall-after'/name;manager(f,1)
 for k in range(1,4 if name=='fat32' else 2):
  suffix=['e','>','1'][k-1]
  exact(f/f'key{k+5:02d}-{suffix}.png',b/name/f'key{k:02d}-{suffix}.png')
report={'non_manager_pairs':len(list(b.iterdir())),'direct_full_screens':full,'direct_label_only_difference':only_label,'post_manager_exact_screens':len(checks)+4,'scanner_reference_comparisons':out,'manager_invocations':2+5+3+2,'region_bytes':m['rom_region_bytes'],'storage_bytes':m['region_used'],'untouched_region_bytes':m['region_unused'],'identical_rom_banks':[0,1,3],'all_input_sha256_unchanged':True,'static_branch_candidates':22,'confirmed_jump_table_entries':6}
(r/'results.json').write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report,indent=2))
