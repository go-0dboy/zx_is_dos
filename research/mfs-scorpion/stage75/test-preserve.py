"""Paired original-HDD target vs candidate, normal ROM paths. No drive writes."""
from pathlib import Path
import hashlib,os,subprocess,sys,tempfile,concurrent.futures
r=Path(__file__).resolve().parent
base=Path(os.environ['LAB49_ROM512']).resolve()
boot=Path(os.environ['LAB57_BOOT_HDI']).resolve()
flop=Path(os.environ['LAB57_CATALOG_TRD']).resolve()
kernel=Path(os.environ['LAB57_KERNEL']).resolve()
old=Path(os.environ['LAB57_BASE512']).resolve()
new=Path(os.environ['MFS_ROM512']).resolve()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(boot)=='826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137'
assert sha(kernel)=='97eb0e1be53fda6c0a7cf51fb09ff07327e3957071e35fb74ec143fe176679ae'
before={p:sha(p) for p in (base,boot,flop,kernel,old,new)}
root=Path(tempfile.mkdtemp());print(root,flush=True)
for n,p in [('baseline',old),('candidate',new)]:
 b=p.read_bytes();assert len(b)==524288;(root/(n+'.rom')).write_bytes(b[:65536])
cases=[('menu','dduuddduuuu',False,False,True),('fatall','e',False,False,True),('hdd','dde',True,False,True),('no-hdd','dde',False,False,False),('trdos-cat','dex',False,True,True),('basic48','dddde',False,False,True)]
def run(case):
 name,keys,verify,floppy,disk=case
 records=[]
 for n in ('baseline','candidate'):
  d=root/name/n;d.mkdir(parents=True)
  env={**os.environ,'BASE_ROM':str(base),'EXPECTED_KERNEL':str(kernel),'MGR_PAYLOAD':str(r/'manager/copy.bin'),'GUARD':'1'}
  if n=='candidate':env['CHECK_REGION']='1'
  if verify:env['VERIFY']='1'
  if floppy:env['FLOPPY']=str(flop)
  q=subprocess.run([r/'preserve-run',root/(n+'.rom'),'15','0',boot if disk else 'none',keys],env=env,cwd=d,capture_output=True,timeout=180)
  (d/'run.log').write_bytes(q.stdout+q.stderr)
  assert q.returncode==0,(name,n,q.returncode,q.stdout[-1000:],q.stderr[-1000:])
  assert b'ATA_WRITES=0' in q.stdout
  records.append((d,q.stdout))
 a,b=records
 # Initial/menu-selection frames include changed title; the final screen
 # for every selected original function must match exactly.
 pa=sorted(a[0].glob('*.ppm'));pb=sorted(b[0].glob('*.ppm'));assert [p.name for p in pa]==[p.name for p in pb]
 matched=sum(x.read_bytes()==y.read_bytes() for x,y in zip(pa,pb))
 final='key%02d-%s.ppm'%(len(keys),keys[-1]) if not verify else 'dev.ppm'
 if name=='trdos-cat':final='cat.ppm'
 if name!='menu':assert (a[0]/final).read_bytes()==(b[0]/final).read_bytes(),(name,final)
 if verify:assert b'STAGE seen=1 diff=0' in b[1] and b'ide+6 channel=9fff len=1629' in b[1]
 print(name,'PASS',f'screens_identical={matched}/{len(pa)}',f'final_identical={name!="menu"}','patched_region_reads=0 ATA_WRITES=0',flush=True)
if len(sys.argv)>1:
 requested=set(sys.argv[1:]);assert requested<={c[0] for c in cases}
 cases=[c for c in cases if c[0] in requested]
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as e:list(e.map(run,cases))
assert all(sha(p)==h for p,h in before.items())
print('all input images unchanged',flush=True)
