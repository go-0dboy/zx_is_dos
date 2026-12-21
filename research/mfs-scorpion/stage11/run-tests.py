from pathlib import Path
import subprocess,os,hashlib,shutil,re,json
from PIL import Image
r=Path(__file__).resolve().parent
os.chdir(r)
def digest(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
original=r/'../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN'
base=r/'target.rom'; patch=r/'experimental.rom'; hdi=r/'boot.hdi'
assert digest(original)=='96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97'
assert digest(base)=='5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93'
assert digest(hdi)=='826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137'
bad=r/'bad-signature.hdi'
if not bad.exists():
 subprocess.run(['cp','--sparse=always',str(hdi),str(bad)],check=True)
 with bad.open('r+b') as f:f.seek(512+510);f.write(b'\x00\x00')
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
  assert 'HOOK_TRACE hook=1 loader=1 ram=1 returned=1' in s,name
  assert 'LOADED_BYTES 1633 diff=0' in s
 if name=='bad_mbr':assert 'MARKER e2' in s
 if name=='no_disk':assert 'MARKER e1' in s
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
print('11 cases PASS; 6 full-screen comparisons + 3 menu-area comparisons; original ROM unchanged')
