"""Exercise modified Lab16 allocator on independent clones, compare full images."""
from pathlib import Path
import concurrent.futures,subprocess,hashlib,os,tempfile,re,json
r=Path(__file__).resolve().parent
base=r/'../stage16/native/isdos.hdi';copybase=r/'../stage14/reproduced/disk02.hdi'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(spec):
 name,src,typ,count,size,nm,confirm,expect,schedule,edits,expected_image=spec
 with tempfile.TemporaryDirectory(dir=r,prefix='align-') as td:
  p=Path(td)/'clone.hdi';subprocess.run(['cp','--sparse=always',str(src),str(p)],check=True)
  with p.open('r+b') as f:
   for off,new in edits:f.seek(off);f.write(new)
  before=sha(p)
  a=[str(r/'copy-run'),str(r/'../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN'),str(r/'../stage11/target.rom'),str(p),str(r/'probe.bin'),str(typ),str(count),str(size),nm,str(confirm),*map(str,schedule)]
  env=dict(os.environ,LAB16_WRITE='YES')
  for k in ('FAIL_WRITE','FAIL_READBACK'):env.pop(k,None)
  proc=subprocess.run(a,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=180)
  log=proc.stdout;(r/f'align-{name}.log').write_text(log)
  assert proc.returncode==0 and f'status={expect}' in log and 'SYSTEM_RAM_DIFF=0' in log
  assert [int(x) for x in re.findall(r'WRITE LBA=(\d+)',log)]==schedule
  after=sha(p)
  assert after==(sha(expected_image) if expected_image else before)
  return name,{'before':before,'after':after,'status':expect,'writes':schedule}
cases=[
 ('preflight',base,3,0,1024,'fmt17',0,'a6',[],[],None),
 ('dirty-last',base,3,0,1024,'fmt17',1,'ec',[],[((43007+1)*512+511,b'\x01')],None),
 ('trd-regression',copybase,1,2,0,'lab16',1,'a5',[35844,35845,32],[],r/'../stage16/native/collection.hdi'),
 # End of last existing record = MFS end minus 511; rounding to next cylinder leaves <512 sectors.
 ('no-space',base,3,0,256,'fmt17',1,'e4',[],[(33*512+64+6,(499744-511-38408).to_bytes(4,'little'))],None),
]
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:out=dict(ex.map(run,cases))
(r/'evidence/align-tests.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
