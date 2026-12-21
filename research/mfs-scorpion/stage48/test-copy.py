from pathlib import Path
import os,subprocess,concurrent.futures,hashlib,sys
r=Path(__file__).resolve().parent
base=r.parents[2]/'pentagon-nemoide/reference/Pentagon1024zp_CE_MX29F004T.BIN'
disk=r/'MFS-Pentagon-Lab-48-delete.trd'
source=r.parent/'stage39/results/fresh.hdi'
filled=r.parent/'stage41/readback-results/readback.hdi'
src=r.parent/'stage14/source.trd'
blank=r.parent/'stage15/blank.trd'
def run(mode):
 d=r/os.environ.get('LAB46_RESULT','copy-results')/mode;d.mkdir(parents=True)
 hd=d/'drive.hdi'
 original=source if mode=='copy-import' else (r/os.environ.get('LAB46_RESULT','copy-results')/'copy-import/drive.hdi' if mode=='copy-export' and os.environ.get('LAB46_ROUNDTRIP')=='YES' else filled)
 subprocess.run(['cp','--sparse=always',str(original),str(hd)],check=True)
 fl=d/'media.trd'
 fl.write_bytes((src if mode=='copy-import' else blank).read_bytes())
 rom=r.parent/'stage11/target.rom' if mode=='copy-stock' else r/'experimental.rom'
 q=subprocess.run(['stdbuf','-oL',str(r/'boot'),str(base),str(rom),str(disk),str(hd),mode,'none' if mode=='copy-missing' else str(fl)],cwd=d,env={**os.environ,'LAB38_WRITE':'YES'},stdout=(d/'run.log').open('w'),stderr=subprocess.STDOUT,timeout=300)
 log=(d/'run.log').read_text()
 assert q.returncode==0,(mode,log[-1500:])
 with original.open('rb') as f,hd.open('rb') as g:
  offset=0
  while data:=f.read(1024*1024):
   expected=bytearray(data)
   if mode=='copy-import':
    lo=(1027+1)*512;hi=lo+655360
    if offset<hi and offset+len(data)>lo:
     start=max(lo,offset);end=min(hi,offset+len(data));expected[start-offset:end-offset]=src.read_bytes()[start-lo:end-lo]
   elif mode=='copy-stale' and offset==0:expected[(1024+1)*512+10]=ord('x')
   assert g.read(len(data))==expected,(mode,offset)
   offset+=len(data)
 assert fl.read_bytes()==(src if mode in ('copy-import','copy-export') else blank).read_bytes()
 if not (mode=='copy-import' and os.environ.get('LAB46_ROUNDTRIP')=='YES'):hd.unlink()
 print(mode,log.splitlines()[-1],flush=True)
cases=sys.argv[1:] or ['copy-stock','copy-cancel','copy-import','copy-export','copy-protected','copy-bootdisk','copy-stale','copy-missing']
if os.environ.get('LAB46_ROUNDTRIP')=='YES':
 assert cases==['copy-import','copy-export']
 for mode in cases:run(mode)
 print('PASS sequential round-trip, byte exact',hashlib.sha256(src.read_bytes()).hexdigest())
else:
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as e:list(e.map(run,cases))
