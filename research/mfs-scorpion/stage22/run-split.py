from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import hashlib,os,subprocess,json
r=Path(__file__).resolve().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
orig=r/'../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN'
roms={'base':r/'../stage11/target.rom','raw':r/'../stage21/experimental.rom','packed':r/'packed.rom'}
hdi=r/'../stage11/boot.hdi';flop=r/'../stage10/bin/HDDMGR.trd'
fixtures=r/'../stage21/fixtures'
media={'mfs':hdi,'none':None,'fat32':fixtures/'fat32/fat-slave.hdi','bad_mbr':fixtures/'bad-mbr.hdi','bad_moa':fixtures/'bad-moa.hdi','overlap':fixtures/'overlap.hdi'}
roms['split']=r/'split.rom'
tracked=[orig,*roms.values(),flop,*[p for p in media.values() if p]]
before={str(p):sha(p) for p in tracked}
env=dict(os.environ,BASE_ROM=str(orig.resolve()),EXPECTED_KERNEL=str((r/'../stage8/images/saved-kernel.bin').resolve()),MGR_PAYLOAD=str((r/'../stage21/browser.bin').resolve()),SCANNER_PAYLOAD=str((r/'../stage21/scanner.bin').resolve()),GUARD='1')
jobs=[]
def add(mode,name,keys,disk='mfs',extra=None,expected=0):jobs.append((mode,name,keys,disk,extra or {},expected))
# Reference and raw control distinguish regressions introduced by Lab21 vs compressed Lab22.
for mode in roms:
 add(mode,'basic','dddde',extra={'BASIC_LINES':str(r/'basic-lines.bin')})
 add(mode,'ramdisk','de',extra={'RAMDISK_TEST':'1','FLOPPY':str(flop.resolve())})
 add(mode,'vectors','',extra={'VECTOR_TEST':'1'},expected=98 if mode=='raw' else 0)
# Packed regression on retained normal modes. Prior Lab21 original direct traces archived and baseline reused for simple screens.
for name,keys,disk,ex in [('menu','dduuddduuuu','mfs',{}),('fatall','e','mfs',{}),('fat32','e>1','fat32',{'FLOPPY':str(flop.resolve())}),('hdd','dde','mfs',{'VERIFY':'1'}),('no_hdd','dde','none',{}),('trdos','dex','mfs',{'FLOPPY':str(flop.resolve())}),('basic_entry','dddde','mfs',{})]:
 add('packed',name,keys,disk,ex)
# Packed actual manager + expanded paths.
add('packed','manager','ddde3nrqdddeq')
add('packed','after_basic','dddeqdddde',extra={'BASIC_LINES':str(r/'basic-lines.bin')})
add('packed','after_ramdisk','dddeqde',extra={'RAMDISK_TEST':'1','FLOPPY':str(flop.resolve())})
add('packed','after_hdd','ddde3nrqdde',extra={'VERIFY':'1'})
add('packed','after_fatall','dddeqe')
add('packed','after_fat32','dddeqe>1','fat32',{'FLOPPY':str(flop.resolve())})
for disk in ('none','bad_mbr','bad_moa','overlap','fat32'):
 add('packed','scan_'+disk,'dddeq',disk)
jobs=[('split',name,keys,disk,{**ex,**({'VECTOR_11E':'1'} if name=='vectors' else {})},expect) for mode,name,keys,disk,ex,expect in jobs if mode=='packed']
jobs.append(('base','vectors_11e','', 'mfs', {'VECTOR_TEST':'1','VECTOR_11E':'1'},0))
def run(j):
 mode,name,keys,disk,extra,expected=j;d=r/'tests-split'/mode/name;d.mkdir(parents=True,exist_ok=False)
 e=env.copy();e.update(extra)
 if mode!='base':e.update(CHECK_REGION='1',SYNC_MENU='1')
 p=subprocess.run([str(r/('split-run' if mode=='split' else 'coverage-run')),str(roms[mode].resolve()),'15','0',str(media[disk].resolve()) if media[disk] else 'none',keys],cwd=d,env=e,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=240)
 (d/'run.log').write_bytes(p.stdout);s=p.stdout.decode(errors='replace')
 for f in d.glob('*.ppm'):Image.open(f).save(f.with_suffix('.png'));f.unlink()
 ok=p.returncode==expected and (('ATA_WRITES=0' in s and 'FDC' in s and 'WRITE=0' in s) if expected==0 else 'UNEXPECTED REGION READ addr=06d8' in s)
 print(mode,name,'PASS' if ok else f'FAIL({p.returncode}, expected {expected})',flush=True)
 if not ok:print(s[-1800:],flush=True)
 return ok
# Limit concurrency because the runtime CPU quota is modest; avoid writing physical images.
with ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(run,jobs))
assert before=={str(p):sha(p) for p in tracked}
(r/'split-input-hashes.json').write_text(json.dumps({os.path.relpath(p,r):v for p,v in ((Path(k),v) for k,v in before.items())},indent=2)+'\n')
print('RESULT',sum(results),'/',len(results),'input hashes unchanged',flush=True);assert all(results)
