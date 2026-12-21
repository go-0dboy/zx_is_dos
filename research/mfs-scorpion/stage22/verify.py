from pathlib import Path
from PIL import Image,ImageChops
import re,hashlib,json
r=Path(__file__).resolve().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def log(d):return (d/'run.log').read_text()
def exact(a,b):
 assert ImageChops.difference(Image.open(a).convert('RGB'),Image.open(b).convert('RGB')).getbbox() is None,(a,b)
for h in ('input-hashes.json','split-input-hashes.json'):
 for p,v in json.loads((r/h).read_text()).items():assert sha(r/p)==v,p
base=(r/'../stage11/target.rom').read_bytes()
layouts={'packed':r/'tests/packed','split':r/'tests-split/split'}
meta={x:json.loads((r/(x+'-placement.json')).read_text()) for x in layouts}
for mode,m in meta.items():
 x=(r/(mode+'.rom')).read_bytes();assert sha(r/(mode+'.rom'))==m['rom_sha256']
 assert x[:32768]==base[:32768] and x[49152:]==base[49152:]
 assert all(0x8000<=i<0xc000 and any(a<=i-0x8000<b for a,b in m['regions']) for i,(u,v) in enumerate(zip(base,x)) if u!=v)
 assert x[0x8600:0x8985]==base[0x8600:0x8985]
assert (r/'split.rom').read_bytes()[0x91a3:0x91eb]==base[0x91a3:0x91eb]
# Decode unmodified ROM48 font from actual 6912-byte screen dumps, assert independently expected results.
font=base[49152:];glyph={font[0x3c00+c*8:0x3c00+c*8+8]:chr(c) for c in range(32,127)}
def decode(b):
 assert len(b)==6912
 return [''.join(glyph.get(bytes(b[((y*8&192)<<5)|(j<<8)|((y*8&56)<<2)|x] for j in range(8)),'?') for x in range(32)).rstrip() for y in range(24)]
refs=r/'tests/base/basic';basic=[]
for i in range(1,11):
 n=f'basic{i:02d}.scr';v=(refs/n).read_bytes()
 for d in [r/'tests/raw/basic',layouts['packed']/'basic',layouts['packed']/'after_basic',layouts['split']/'basic',layouts['split']/'after_basic']:
  assert (d/n).read_bytes()==v,(d,n)
 basic.append(decode(v))
assert '5' in basic[0] and 'LAB22=42' in basic[2]
assert all(x in basic[7] for x in ('1','4','9','0 OK, 30:1'))
assert '6 Number too big, 0:1' in basic[8]
assert 'RECOVERY' in basic[9] and '0 OK, 0:1' in basic[9]
(r/'basic-screen-text.json').write_text(json.dumps(basic,indent=2)+'\n')
# Native TR-DOS sector interface: RAM disk D tested in-memory, then two full read-only FDD A tracks.
rd=r/'tests/base/ramdisk';evidence=(rd/'ramdisk-evidence.bin').read_bytes();assert len(evidence)==768
for d in [rd,r/'tests/raw/ramdisk',layouts['packed']/'ramdisk',layouts['packed']/'after_ramdisk',layouts['split']/'ramdisk',layouts['split']/'after_ramdisk']:
 s=log(d);assert (d/'ramdisk-evidence.bin').read_bytes()==evidence
 assert all(t in s for t in ('RAMDISK D READBACK diff=0','RAMDISK D RESTORE diff=0','RAMDISK D NEIGHBOR diff=0','FDD A TRACK 0 diff=0','FDD A TRACK 1 diff=0','FDC_COMMANDS=84 READ=32 WRITE=0','ATA_WRITES=0'))
# Negative control: Lab21's raw placement actually interrupts old vector 0121.
v=log(r/'tests/raw/vectors');assert 'UNEXPECTED REGION READ addr=06d8' in v and 'prev_phys_m1=008121' in v
v1=log(r/'tests/base/vectors');v2=log(layouts['packed']/'vectors')
for s in (v1,v2):assert 'VECTOR121 A=41 carry=1 latch=0 steps=13' in s and 'VECTOR124 A=42 counter=1 char=42 steps=14' in s and 'LEGACY_READS 31 M1 19' in s
v1=log(r/'tests-split/base/vectors_11e');v2=log(layouts['split']/'vectors')
for s in (v1,v2):assert all(t in s for t in ('VECTOR121 A=41 carry=1 latch=0 steps=13','VECTOR124 A=42 counter=1 char=42 steps=14','VECTOR11E DONE steps=173 ports=11','LEGACY_READS 303 M1 199'))
port=lambda s:re.findall(r'VECTOR11E_PORT ([0-9a-f]{4}) ([0-9a-f]{2})',s)
assert len(port(v1))==11 and port(v1)==port(v2)
# Exact evidence from Lab21 baseline and the repeated menu paths.
old=r/'../stage21/tests-attempt1/baseline';ref=r/'../stage21/tests-attempt1/reference'
res={}
for mode,t in layouts.items():
 full=label=0
 for a,b in [('menu','menu'),('fatall','fatall'),('fat32','fat32'),('hdd','hdd'),('no_hdd','no_hdd'),('trdos','trdos'),('basic48','basic_entry')]:
  x=old/a;y=t/b
  assert sorted(p.name for p in x.glob('*.png'))==sorted(p.name for p in y.glob('*.png'))
  for p in x.glob('*.png'):
   diff=ImageChops.difference(Image.open(p),Image.open(y/p.name)).getbbox()
   if diff: assert 64<=diff[0]<=diff[2]<=144 and 88<=diff[1]<=diff[3]<=96;label+=1
   else:full+=1
 assert (full,label)==(10,27)
 checks=[('after_hdd','key11-e.png','hdd','key03-e.png'),('after_hdd','dev.png','hdd','dev.png'),('after_fatall','key06-e.png','fatall','key01-e.png'),('after_fat32','key06-e.png','fat32','key01-e.png'),('after_fat32','key07->.png','fat32','key02->.png'),('after_fat32','key08-1.png','fat32','key03-1.png'),('after_ramdisk','key07-e.png','trdos','key02-e.png'),('after_basic','key10-e.png','basic48','key05-e.png')]
 for a,b,c,d in checks:exact(t/a/b,old/c/d)
 # API content and real screen path.
 for n in ('key04-e.png','key05-3.png','key06-n.png','key07-r.png','key12-e.png'):
  exact(t/'manager'/n,r/'../stage21/retry/manager'/n)
 n_inv=0
 for p in t.iterdir():
  if p.name=='vectors':continue
  s=log(p)
  assert 'LEGACY_READS 0 M1 0' in s and 'ATA_WRITES=0' in s
  assert re.findall(r'VECTOR [0-9a-f]{4} count=(\d+)',s)==['0']*6
  if p.name in ('fatall','fat32','after_fatall','after_fat32'):assert 'RAM_BRIDGE 5b2f=2236 5b34=2156' in s
  else:assert 'RAM_BRIDGE 5b2f=0 5b34=0' in s
  n=2 if p.name=='manager' else 1 if p.name.startswith(('after_','scan_')) else 0
  assert f'HOOK_TRACE hook={n} loader={n} scanner={n} scan_return={n} ram={n} returned={n}' in s,(p,s[-500:])
  if n:
   n_inv+=n
   assert s.count(f"SCANNER_BYTES 3517 diff=0 reads={meta[mode]['scanner_stored']}")==n
   assert s.count(f"LOADED_BYTES 1530 diff=0 reads={meta[mode]['browser_stored']}")==n
   assert len(re.findall(r'AT_EXIT BANK2_RAM_DIFF=0 SCREEN_DIFF=\d+ NON_SCREEN_DIFF=0',s))==n
   assert len(re.findall(r'WRITE_WATCH outside=0 screen=\d+ min_sp=57[0-9a-f]{2}',s))==n
   media={'scan_none':'no_disk'}.get(p.name,p.name.removeprefix('scan_') if p.name.startswith('scan_') else 'fat32' if p.name=='after_fat32' else 'good')
   expected=re.findall(r'SCAN_API ([0-9a-f]+)',log(ref/media));actual=re.findall(r'SCAN_API ([0-9a-f]+)',s)
   assert len(expected)==1 and len(actual)==n and all(a==expected[0] for a in actual),(p,media)
  if p.name in ('hdd','after_hdd'):assert 'STAGE seen=1 diff=0' in s and all(f'{q} maps to 2' in s for q in 'SQT')
 assert n_inv==12
 res[mode]={'storage_bytes':meta[mode]['total_stored'],'untouched_window_bytes':meta[mode]['untouched_window_bytes'],'direct_full_screens':full,'direct_label_only_screens':label,'post_manager_exact_screens':len(checks),'manager_examples_exact':5,'manager_invocations':n_inv,'normal_legacy_rom2_read_count':0}
# The initial address-only bridge counter falsely conflated Fatall RAM code with ROM2.
# Repeated runs examine the exact bytes at instruction fetch.
bridge_cases=0
for mode in ('base','packed','split'):
 for d in (r/'bridge-check'/mode).iterdir():
  s=log(d)
  assert 'BRIDGE_SIGNATURE ROM2=0,0 OTHER=2236,2156' in s and 'LEGACY_READS 0 M1 0' in s
  assert 'BRIDGE_EXEC addr=5b34 signature=OTHER bytes=0c20280804cb19d8' in s
  assert 'BRIDGE_EXEC addr=5b2f signature=OTHER bytes=01ff0418d40c2028' in s
  assert 'ATA_WRITES=0' in s
  original=r/'bridge-check/base'/d.name.removeprefix('after_')
  if d.name.startswith('after_'):
   for k,c in enumerate(('e','>','1') if 'fat32' in d.name else ('e',),1):exact(d/f'key{k+5:02d}-{c}.png',original/f'key{k:02d}-{c}.png')
  else:
   for p in original.glob('key*.png'):exact(d/p.name,p)
  bridge_cases+=1
assert bridge_cases==10
audit=json.loads((r/'audit.json').read_text())
result={'layouts':res,'basic_screen_comparisons_byte_identical':50,'ramdisk_evidence_comparisons':5,'ramdisk_bytes_each':256,'fdc_tracks_each':2,'vector_11e_port_sequence':port(v2),'raw_negative_vector_test':'guard exit 98 on actual physical ROM2 #06D8','static_candidates':{m:audit['layouts'][m]['count'] for m in audit['layouts']},'fatall_bridge_signature_cases':bridge_cases,'fatall_bridge_address_counts':[2236,2156],'fatall_ROM2_bridge_signature_hits':0,'all_inputs_sha256_unchanged':True,'original_unchanged_rom_pages':[0,1,3]}
(r/'results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
