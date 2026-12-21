from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import hashlib,os,subprocess,sys,json
r=Path(__file__).resolve().parent
original=r/'../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN'
hdi=r/'../stage11/boot.hdi';flop=r/'../stage10/bin/HDDMGR.trd'
rom=r/(sys.argv[1] if len(sys.argv)>1 else 'extended.rom')
group=sys.argv[2] if len(sys.argv)>2 else 'baseline'
cases=[('menu','dduuddduuuu',False,False,True),('fatall','e',False,False,True),('hdd','dde',True,False,True),('no_hdd','dde',False,False,False),('trdos','dex',False,True,True),('basic48','dddde',False,False,True),('manager','ddde3nrqdddeq',False,False,True),('manager_then_boot','ddde3nrqdde',True,False,True),('manager_then_trdos','dddeqde',False,True,True),('manager_then_basic','dddeqdddde',False,False,True)]
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
before=sha(hdi)
env=dict(os.environ,BASE_ROM=str(original.resolve()),EXPECTED_KERNEL=str((r/'../stage8/images/saved-kernel.bin').resolve()),MGR_PAYLOAD=str((r/'../stage12/probe.bin').resolve()),GUARD='1')
def run(case):
 name,keys,verify,floppy,disk=case;d=r/group/name;d.mkdir(parents=True,exist_ok=True)
 e=env.copy()
 if verify:e['VERIFY']='1'
 if floppy:e['FLOPPY']=str(flop.resolve())
 p=subprocess.run([str(r/'coverage-run'),str(rom),'15','0',str(hdi) if disk else 'none',keys],env=e,cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=90)
 (d/'run.log').write_bytes(p.stdout);s=p.stdout.decode(errors='replace')
 if p.returncode!=0:
  print(name,"FAILED",p.returncode,s[-400:],flush=True);return name,False
 assert 'ATA_WRITES=0' in s
 for f in d.glob('*.ppm'):
  Image.open(f).save(f.with_suffix('.png'));f.unlink()
 print(name, s.splitlines()[-4:],flush=True)
 return name,True
with ThreadPoolExecutor(max_workers=3) as pool:results=list(pool.map(run,cases))
assert all(ok for _,ok in results), results
assert before==sha(hdi)
print('HDI unchanged', before)
