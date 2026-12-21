from pathlib import Path
import subprocess,concurrent.futures,hashlib
r=Path(__file__).resolve().parent
base=r.parents[2]/'pentagon-nemoide/reference/Pentagon1024zp_CE_MX29F004T.BIN';rom=r.parent/'stage11/target.rom'
disk=r/'MFS-Pentagon-Lab-45-overlay.trd'
cases={'valid':r.parent/'stage11/boot.hdi','absent':'none','foreign':r.parent/'stage36/fixtures/foreign.hdi','bad-signature':r.parent/'stage36/fixtures/bad-signature.hdi','bad-root':r.parent/'stage36/fixtures/bad-root.hdi','fresh-mfs':r.parent/'stage36/ref-980/blank.hdi'}
def run(item):
 mode,hd=item;d=r/'read-results'/mode;d.mkdir(parents=True)
 def digest():return hashlib.file_digest(open(hd,'rb'),'sha256').hexdigest() if hd!='none' else None
 before=digest()
 q=subprocess.run([str(r/'boot'),str(base),str(rom),str(disk),str(hd),mode],cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=240)
 log=q.stdout.decode();(d/'run.log').write_text(log)
 assert q.returncode==0,(mode,log[-1500:])
 assert digest()==before and 'OVERLAY bytes intact' in log
 print(mode,log.splitlines()[-1],flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as e:list(e.map(run,cases.items()))
