from pathlib import Path
import runpy,subprocess,os
r=Path(__file__).resolve().parent
f=runpy.run_path(str(r/'test-gap.py'));create=f['create'];pad=f['pad'];ref=f['ref'];rec=f['rec']
base=Path(os.environ['LAB49_ROM512']).resolve() if 'LAB49_ROM512' in os.environ else next(r.parents[1].glob('project_sources/01-*'))
rom=r.parent/'stage11/target.rom'
for mode in ('gap-confirm','gap-cancel','gap-stale','gap-then-append'):
 d=r/'ui-results'/mode;d.mkdir(parents=True)
 p=d/'work.hdi';original=d/'original.hdi';create(original,[pad,ref])
 subprocess.run(['cp','--sparse=always',str(original),str(p)],check=True)
 q=subprocess.run([str(r/'ui-run'),str(base),str(rom),str(r/'MFS-Pentagon-Lab-49-gap.trd'),str(p),mode],cwd=d,env={**os.environ,'LAB38_WRITE':'YES'},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=180)
 log=q.stdout.decode();(d/'run.log').write_text(log)
 assert q.returncode==0,(mode,log[-2000:])
 with original.open('rb') as a,p.open('rb') as b:
  off=0
  while data:=a.read(1024*1024):
   x=bytearray(data)
   if off==0 and mode=='gap-confirm':x[33*512:35*512]=(pad+rec(3,1024,512,'new')+ref).ljust(1022,b'\0')+b'T\xaa'
   if off==0 and mode=="gap-stale":x[33*512+6:33*512+8]=bytes.fromhex("e803")
   assert x==b.read(len(x)),(mode,off)
   off+=len(x)
 print(mode,log.splitlines()[-1],flush=True)
 p.unlink();original.unlink()
