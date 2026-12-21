from pathlib import Path
import subprocess,os,hashlib,json,re
from PIL import Image,ImageChops
r=Path(__file__).resolve().parent
def digest(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
original=r/'../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN';hdi=r/'../stage11/boot.hdi';rom=r/'extended.rom'
assert digest(original)=='96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97'
assert digest(hdi)=='826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137'
assert digest(rom)=='b47a98d55563f29ccbb94ffd529ba5ca3bfa0644d64023951fc178d784314272'
env=dict(os.environ,BASE_ROM=str(original.resolve()),EXPECTED_KERNEL=str((r/'../stage8/images/saved-kernel.bin').resolve()),MGR_PAYLOAD=str(r/'probe.bin'),GUARD='1')
cases=[('browse_boot','ddde3nrqdde',True,None,'key11-e.png','cold_base/key03-e.png'),
 ('trdos_after','dddeqde',False,r/'../stage10/bin/HDDMGR.trd','key07-e.png','trdos_base/key02-e.png'),
 ('basic_after','dddeqdddde',False,None,'key10-e.png','basic_base/key05-e.png')]
result={}
for name,keys,boot,floppy,screen,baseline in cases:
 d=r/'extended-tests'/name;d.mkdir(parents=True,exist_ok=True)
 e=env.copy()
 if boot:e['VERIFY']='1'
 if floppy:e['FLOPPY']=str(floppy.resolve())
 p=subprocess.run([str(r/'menu-run-extended'),str(rom),'15','0',str(hdi),keys],env=e,cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=90)
 (d/'run.log').write_bytes(p.stdout);assert p.returncode==0,(name,p.returncode,p.stdout[-1000:])
 s=p.stdout.decode();assert 'LOADER PC=3cad' in s and 'LOADED_BYTES 1513 diff=0' in s
 assert 'HOOK_TRACE hook=1 loader=1 ram=1 returned=1' in s and 'WRITE_WATCH outside=0' in s
 assert re.search(r'AT_EXIT BANK2_RAM_DIFF=0 SCREEN_DIFF=\d+ NON_SCREEN_DIFF=0',s)
 assert 'ATA_WRITES=0' in s
 if boot:assert 'STAGE seen=1 diff=0' in s and all(f'{x} maps to 2' in s for x in 'SQT')
 for f in d.glob('*.ppm'):
  Image.open(f).save(f.with_suffix('.png'));f.unlink()
 assert ImageChops.difference(Image.open(d/screen),Image.open(r/'tests'/baseline)).getbbox() is None
 assert digest(hdi)=='826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137'
 result[name]={'screen':screen,'baseline':baseline,'ata':{k:len(re.findall('OUT [0-9a-f]{2}f0 '+k+' ',s)) for k in ('ec','20','21')}}
 print(name,result[name],flush=True)
(r/'extended-tests/results.json').write_text(json.dumps(result,indent=2))
print('3 extended variant cases PASS')
