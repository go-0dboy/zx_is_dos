from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import os,subprocess
r=Path(__file__).resolve().parent
env=dict(os.environ,BASE_ROM=str((r/'../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN').resolve()),EXPECTED_KERNEL=str((r/'../stage8/images/saved-kernel.bin').resolve()),MGR_PAYLOAD=str((r/'../stage21/browser.bin').resolve()),SCANNER_PAYLOAD=str((r/'../stage21/scanner.bin').resolve()),GUARD='1')
jobs=[]
for mode in ('base','packed','split'):
 for name,keys,fat in [('fatall','e',False),('fat32','e>1',True),('after_fatall','dddeqe',False),('after_fat32','dddeqe>1',True)]:
  if mode=='base' and name.startswith('after_'):continue
  jobs.append((mode,name,keys,fat))
def run(j):
 mode,name,keys,fat=j;d=r/'bridge-check'/mode/name;d.mkdir(parents=True,exist_ok=False)
 e=env.copy()
 if mode!='base':e.update(CHECK_REGION='1',SYNC_MENU='1')
 if fat:e['FLOPPY']=str((r/'../stage10/bin/HDDMGR.trd').resolve())
 rom=r/('..'+'/stage11/target.rom' if mode=='base' else mode+'.rom')
 disk=r/('../stage21/fixtures/fat32/fat-slave.hdi' if fat else '../stage11/boot.hdi')
 exe=r/('coverage-run' if mode=='base' else mode+'-run')
 p=subprocess.run([str(exe),str(rom.resolve()),'15','0',str(disk.resolve()),keys],env=e,cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=180)
 s=p.stdout.decode();(d/'run.log').write_text(s);assert p.returncode==0,(mode,name,s[-1200:])
 for f in d.glob('*.ppm'):Image.open(f).save(f.with_suffix('.png'));f.unlink()
 print(mode,name, [l for l in s.splitlines() if l.startswith(('BRIDGE_SIGNATURE','BRIDGE_EXEC','LEGACY_READS'))],flush=True)
 return True
with ThreadPoolExecutor(max_workers=4) as t:assert all(t.map(run,jobs))
