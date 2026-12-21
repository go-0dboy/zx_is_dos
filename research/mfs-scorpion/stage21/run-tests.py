from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import hashlib,os,subprocess,json
r=Path(__file__).resolve().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
orig=r/'../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN'
base=r/'../stage11/target.rom';candidate=r/'experimental.rom';hdi=r/'../stage11/boot.hdi'
flop=r/'../stage10/bin/HDDMGR.trd'
inputs={'good':hdi,'no_disk':None,'bad_mbr':r/'fixtures/bad-mbr.hdi','bad_moa':r/'fixtures/bad-moa.hdi','overlap':r/'fixtures/overlap.hdi','fat32':r/'fixtures/fat32/fat-slave.hdi'}
tracked=[orig,base,hdi,flop,candidate,*[p for p in inputs.values() if p and p!=hdi]]
before={str(p.relative_to(r) if p.is_relative_to(r) else p):sha(p) for p in tracked}
env=dict(os.environ,BASE_ROM=str(orig.resolve()),EXPECTED_KERNEL=str((r/'../stage8/images/saved-kernel.bin').resolve()),MGR_PAYLOAD=str((r/'browser.bin').resolve()),SCANNER_PAYLOAD=str((r/'scanner.bin').resolve()),GUARD='1')
jobs=[]
# Non-manager regression: exact original ROM vs candidate, no ROM1/0/3 modification.
direct=[('menu','dduuddduuuu','good',False,False),('fatall','e','good',False,False),('hdd','dde','good',True,False),('no_hdd','dde','no_disk',False,False),('trdos','dex','good',False,True),('basic48','dddde','good',False,False),('fat32','e>1','fat32',False,True)]
for mode in ('baseline','candidate'):
 for name,keys,media,verify,fdd in direct:jobs.append((mode,name,keys,media,verify,fdd))
# Menu load + return tests.
for name,keys,verify,fdd in [('manager','ddde3nrqdddeq',False,False),('manager_then_boot','ddde3nrqdde',True,False),('manager_then_trdos','dddeqdex',False,True),('manager_then_basic','dddeqdddde',False,False)]:
 jobs.append(('candidate',name,keys,'good',verify,fdd))
# Reference: freshly loaded unmodified Lab18 binary; isolated host injection, NOT normal menu path.
for media in inputs:
 jobs.append(('reference',media,'',media,False,False))
 if media!='good':jobs.append(('candidate','scan_'+media,'dddeq',media,False,False))
def run(job):
 mode,name,keys,media,verify,fdd=job
 folder=r/'tests'/mode/name;folder.mkdir(parents=True,exist_ok=False);e=env.copy()
 if mode=='candidate':e['CHECK_REGION']='1';e['SYNC_MENU']='1'
 if mode=='reference':e['SCAN_REFERENCE']=str((r/'../stage18/manager.bin').resolve())
 if verify:e['VERIFY']='1'
 if fdd:e['FLOPPY']=str(flop.resolve())
 p=subprocess.run([str(r/'coverage-run'),str(candidate if mode=='candidate' else base),'15','0',str(inputs[media].resolve()) if inputs[media] else 'none',keys],env=e,cwd=folder,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=180)
 (folder/'run.log').write_bytes(p.stdout);s=p.stdout.decode(errors='replace')
 for f in folder.glob('*.ppm'):Image.open(f).save(f.with_suffix('.png'));f.unlink()
 ok=p.returncode==0 and 'ATA_WRITES=0' in s
 print(mode,name,'OK' if ok else f'FAIL {p.returncode}',flush=True)
 if not ok:print(s[-1300:],flush=True)
 return ok
with ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(run,jobs))
after={str(p.relative_to(r) if p.is_relative_to(r) else p):sha(p) for p in tracked}
assert before==after
(r/'input-hashes.json').write_text(json.dumps({str(p.relative_to(r) if p.is_relative_to(r) else p.relative_to(r.parent.parent)):sha(p) for p in tracked},indent=2)+'\n')
print('RESULT',sum(results),'/',len(results),'all input hashes unchanged',flush=True)
assert all(results)
