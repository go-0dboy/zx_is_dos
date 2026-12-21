from pathlib import Path
import subprocess,os,hashlib,shutil,re,json
from PIL import Image
r=Path(__file__).resolve().parent
os.chdir(r)
def digest(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
original=r/'../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN'
base=r/'../stage11/target.rom'; patch=r/'experimental.rom'; hdi=r/'../stage11/boot.hdi'
assert digest(original)=='96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97'
assert digest(base)=='5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93'
assert digest(hdi)=='826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137'
# All mutations on new sparse test copies, never the source.
def fixture(name,changes):
 p=r/(name+'.hdi')
 if p.exists():p.unlink()
 subprocess.run(['cp','--sparse=always',str(hdi),str(p)],check=True)
 with p.open('r+b') as f:
  for pos,data in changes:f.seek(pos);f.write(data)
 return p
bad=fixture('bad-signature',[(512+510,b'\0\0')])
with hdi.open('rb') as f:
 start=512+32*512;f.seek(start);table=f.read(1024)
 assert table[32]==1 and table[42:48]==b'games '
 desc=table[32:48]
 assert table[62*16:63*16]==bytes(16)
last=fixture('last-slot',[(start+32,bytes(16)),(start+62*16,desc)])
# Bad TR/54AA marker in selected collection index, separate test.
child=fixture('bad-child',[(512+33280*512+1020,b'\0\0')])
flop=r/'../stage10/bin/HDDMGR.trd'
env=dict(os.environ,BASE_ROM=str(original.resolve()),EXPECTED_KERNEL=str((r/'../stage8/images/saved-kernel.bin').resolve()),MGR_PAYLOAD=str(r/'probe.bin'),GUARD='1')
cases=[
 ('browse_boot',patch,hdi,'ddde3nrqdde',True,None),
 ('cold_base',base,hdi,'dde',True,None),
 ('cold_patch',patch,hdi,'dde',True,None),
 ('bad_mbr',patch,bad,'dddeq',False,None),
 ('no_disk',patch,None,'dddeq',False,None),
 ('trdos_base',base,hdi,'de',False,flop),
 ('trdos_patch',patch,hdi,'de',False,flop),
 ('trdos_after',patch,hdi,'dddeqde',False,flop),
 ('basic_base',base,hdi,'dddde',False,None),
 ('basic_patch',patch,hdi,'dddde',False,None),
 ('basic_after',patch,hdi,'dddeqdddde',False,None),
 ('last_slot',patch,last,'dddep43nprq',False,None),
 ('bad_child',patch,child,'ddde3q',False,None),
 ('repeat',patch,hdi,'dddeqddde3q',False,None),
]
results={}
for name,rom,disk,keys,boot,floppy in cases:
 d=r/'tests'/name;d.mkdir(parents=True,exist_ok=True)
 before=digest(disk) if disk else None
 e=env.copy()
 if floppy:e['FLOPPY']=str(floppy.resolve())
 if boot:e['VERIFY']='1'
 if os.getenv('VERIFY_LOGS_ONLY'):
  p=subprocess.CompletedProcess([],0,(d/'run.log').read_bytes())
 else:
  p=subprocess.run([str(r/'menu-run'),str(rom),'15','0',str(disk) if disk else 'none',keys],env=e,cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=90)
  (d/'run.log').write_bytes(p.stdout)
 assert p.returncode==0,(name,p.returncode,p.stdout[-1000:])
 s=p.stdout.decode();assert 'ATA_WRITES=0' in s
 if disk:assert before==digest(disk)
 for f in d.glob('*.ppm'):
  im=Image.open(f);im.save(f.with_suffix('.png'));f.unlink()
 if 'ddde' in keys and name not in ('basic_base','basic_patch'):
  count=2 if name=='repeat' else 1
  assert f'HOOK_TRACE hook={count} loader=1 ram=1 returned={count}' in s,name
  assert s.count('LOADED_BYTES 1513 diff=0')==count
  assert len(re.findall(r'AT_EXIT BANK2_RAM_DIFF=0 SCREEN_DIFF=\d+ NON_SCREEN_DIFF=0',s))==count
  assert s.count('WRITE_WATCH outside=0')==count
 if name=='bad_mbr':assert 'MARKER e2' in s
 if name=='no_disk':assert 'MARKER e1' in s
 if name=='bad_child':assert 'MARKER e6' in s
 if boot:assert 'STAGE seen=1 diff=0' in s and all(f'{x} maps to 2' in s for x in 'SQT')
 counts={k:len(re.findall('OUT [0-9a-f]{2}f0 '+k+' ',s)) for k in ('ec','20','21')}
 results[name]={'ata':counts,'hd_sha256':before,'last':s.splitlines()[-1]}
 print(name,results[name],flush=True)
comparisons=[]
def same(a,b,region=None):
 from PIL import ImageChops
 x,y=[Image.open(r/'tests'/q) for q in (a,b)]
 if region:x,y=x.crop(region),y.crop(region)
 bbox=ImageChops.difference(x,y).getbbox()
 comparisons.append({'a':a,'b':b,'region':region,'difference_bbox':bbox})
 assert bbox is None,(a,b,bbox)
# Return redraws main menu; bottom copyright line is not restored.
for case,end in [('browse_boot','key08-q.png'),('bad_mbr','key05-q.png'),('no_disk','key05-q.png')]:
 same(case+'/start.png',case+'/'+end,(0,0,256,184))
same('trdos_base/key02-e.png','trdos_patch/key02-e.png')
same('trdos_base/key02-e.png','trdos_after/key07-e.png')
same('basic_base/key05-e.png','basic_patch/key05-e.png')
same('basic_base/key05-e.png','basic_after/key10-e.png')
same('cold_base/key03-e.png','cold_patch/key03-e.png')
same('cold_base/key03-e.png','browse_boot/key11-e.png')
(r/'tests/results.json').write_text(json.dumps({'cases':results,'comparisons':comparisons},indent=2))
assert digest(original)=='96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97'
print('14 cases PASS; 6 full-screen comparisons + 3 menu-area comparisons; original ROM unchanged')
