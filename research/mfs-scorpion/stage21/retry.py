from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import os,subprocess
from PIL import Image,ImageChops
r=Path(__file__).resolve().parent
env=dict(os.environ,BASE_ROM=str((r/'../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN').resolve()),EXPECTED_KERNEL=str((r/'../stage8/images/saved-kernel.bin').resolve()),MGR_PAYLOAD=str(r/'browser.bin'),SCANNER_PAYLOAD=str(r/'scanner.bin'),GUARD='1',CHECK_REGION='1',SYNC_MENU='1')
jobs=[('manager','ddde3nrqdddeq',2,False,False),('manager_then_boot','ddde3nrqdde',1,True,False),('manager_then_trdos','dddeqdex',1,False,True),('manager_then_basic','dddeqdddde',1,False,False)]
def run(j):
 name,keys,n,verify,fdd=j;d=r/'retry'/name;d.mkdir(parents=True,exist_ok=False);e=env.copy()
 if verify:e['VERIFY']='1'
 if fdd:e['FLOPPY']=str((r/'../stage10/bin/HDDMGR.trd').resolve())
 p=subprocess.run([str(r/'coverage-run'),str(r/'experimental.rom'),'15','0',str((r/'../stage11/boot.hdi').resolve()),keys],env=e,cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=180)
 s=p.stdout.decode();(d/'run.log').write_text(s)
 for f in d.glob('*.ppm'):Image.open(f).save(f.with_suffix('.png'));f.unlink()
 assert p.returncode==0,(name,s[-1000:])
 assert f'HOOK_TRACE hook={n} loader={n} scanner={n} scan_return={n} ram={n} returned={n}' in s,(name,s[-1000:])
 print(name,'PASS',flush=True)
 return True
with ThreadPoolExecutor(max_workers=4) as t:assert all(t.map(run,jobs))
