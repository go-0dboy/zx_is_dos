from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image,ImageChops
import os,subprocess
r=Path(__file__).resolve().parent
env=dict(os.environ,BASE_ROM=str((r/'../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN').resolve()),EXPECTED_KERNEL=str((r/'../stage8/images/saved-kernel.bin').resolve()),MGR_PAYLOAD=str(r/'browser.bin'),SCANNER_PAYLOAD=str(r/'scanner.bin'),GUARD='1',CHECK_REGION='1',SYNC_MENU='1')
def run(fat):
 name='fat32' if fat else 'fatall';d=r/'fatall-after'/name;d.mkdir(parents=True,exist_ok=False);e=env.copy()
 if fat:e['FLOPPY']=str((r/'../stage10/bin/HDDMGR.trd').resolve())
 disk=r/('fixtures/fat32/fat-slave.hdi' if fat else '../stage11/boot.hdi')
 keys='dddeqe>1' if fat else 'dddeqe'
 p=subprocess.run([str(r/'coverage-run'),str(r/'experimental.rom'),'15','0',str(disk.resolve()),keys],env=e,cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=180)
 s=p.stdout.decode();(d/'run.log').write_text(s);assert p.returncode==0,(name,s[-1000:])
 assert 'HOOK_TRACE hook=1 loader=1 scanner=1 scan_return=1 ram=1 returned=1' in s and 'ATA_WRITES=0' in s
 for f in d.glob('*.ppm'):Image.open(f).save(f.with_suffix('.png'));f.unlink()
 for k in range(1,4 if fat else 2):
  suffix=['e','>','1'][k-1];base=(r/('tests' if (r/'tests').exists() else 'tests-attempt1')/'baseline')/name/f'key{k:02d}-{suffix}.png';new=d/f'key{k+5:02d}-{suffix}.png'
  assert ImageChops.difference(Image.open(base),Image.open(new)).getbbox() is None,(name,suffix)
 print(name,'PASS',flush=True);return True
with ThreadPoolExecutor(max_workers=2) as t:assert all(t.map(run,(False,True)))
