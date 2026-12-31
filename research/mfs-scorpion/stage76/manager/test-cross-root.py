"""Direct real-Z80 tests: exact sector order, intermediate root, and fault states."""
from pathlib import Path
import os, re, runpy, subprocess, tempfile, sys
r=Path(__file__).resolve().parent
f=runpy.run_path(str(r/'test-gap.py'));create,rec,pad,sha=[f[k] for k in ('create','rec','pad','sha')]
create.__globals__['cap']=40960 # sufficient for all 63 descriptors; smaller independent HDIs
def table(rows):return b''.join(rows).ljust(1022,b'\0')+b'T\xaa'
def rows(count,slot=None,gap=512):
 return [pad]+[rec(3,1024+(i-1)*512+(gap if slot is not None and i>=slot else 0),512,f'd{i:02}') for i in range(1,count)]
def cmd(p,gap,typ,confirm,start,end,target,chosen=(0,0)):
 return [str(r/'gap-run'),str(r/'creator.bin'),str(r/'base-common.bin'),str(p),str(gap),str(typ),'256','new',str(int(confirm)),str(start),str(end),str(target),str(r/'helper.bin'),str(chosen[0]),str(chosen[1]),str(r/'shared.bin')]
def check(name,kind,count,slot,stage='full',mode=3,gaplen=512,profile='50',flush_fail=0,flush_status='41',timeout=False):
 if len(sys.argv)>1 and name not in sys.argv[1:]:return
 d=Path(tmp)/name;d.mkdir();p=d/'work.hdi';before=d/'before.hdi'
 old=rows(count,slot if kind!='delete' else None,gaplen);root=table(old)
 create(before,old,False)
 # The allocation must be metadata-only even when the gap contains old data.
 if kind=='insert':
  with before.open('r+b') as fw:fw.seek((1024+(slot-1)*512+1)*512);fw.write(b'OLD DATA')
 subprocess.run(['cp','--sparse=always',before,p],check=True)
 order=[33,32] if kind=='insert' else [32,33]
 env={**os.environ,'MFS_TRACE_READS':'1','MFS_FLUSH_PROFILE':profile}
 start=1024+(slot-1)*512;end=start+512
 target=0 if stage in ('preview','list','trd-refusal','stale','unsupported','unsupported-list','unsupported-preview') else order[0]
 if target:env['MFS_ROOT_ORDER']=','.join(map(str,order))
 if kind=='delete':env['MFS_TEST_DELETE']=str(slot)
 new=table(old[:slot]+([rec(3,start,512,'new')] if kind=='insert' else [])+old[slot+(kind=='delete'):])
 if stage=='deny-first':env['MFS_DENY_WRITE']='1'
 if stage=='deny-second':env['MFS_DENY_WRITE']='2'
 if stage=='verify-first':env['MFS_DENY_VERIFY']='1'
 if stage=='verify-second':env['MFS_DENY_VERIFY']='2'
 if flush_fail:
  env.update(MFS_DENY_FLUSH=str(flush_fail),MFS_FLUSH_STATUS=flush_status,MFS_SIM_POWERLOSS='1')
  if timeout:env['MFS_FLUSH_TIMEOUT']='1'
 want='a6' if stage in ('preview','list','unsupported-list') else 'ea' if stage in ('trd-refusal','stale','unsupported','unsupported-preview') else 'e8' if stage.startswith('deny') or flush_fail else 'e9' if stage.startswith('verify') else 'a5'
 expected_writes=flush_fail if flush_fail else 0 if not target or stage=='deny-first' else 1 if stage in ('deny-second','verify-first') else 2
 expected_verified=flush_fail if flush_fail else 0 if expected_writes==0 or stage=='verify-first' else 1 if stage in ('deny-second','verify-second') else 2
 q=subprocess.run(cmd(p,0 if kind=='delete' else 2 if stage in ('list','unsupported-list') else mode,1 if stage=='trd-refusal' else 3,stage not in ('preview','list','unsupported-list','unsupported-preview'),start+1 if stage=='stale' else start,end,target,(start,start+gaplen)),cwd=d,env=env,capture_output=True,text=True,timeout=30)
 log=q.stdout+q.stderr
 assert q.returncode==0 and f'STATUS={want}' in log and f'writes={expected_writes} verified={expected_verified}' in log,(name,log)
 assert [int(x) for x in re.findall(r'^WRITE LBA=(\d+)',log,re.M)]==order[:expected_writes],(name,log)
 if stage=='list':assert f'GAPS=1 {start}:{start+gaplen}' in log,(name,log)
 if stage=='unsupported-list':assert 'GAPS=0\n' in log,(name,log)
 expected_issued=expected_verified
 expected_durable=flush_fail-1 if flush_fail else expected_verified
 assert f'FLUSH issued={expected_issued} durable={expected_durable}' in log,(name,log)
 persisted=expected_durable if flush_fail else expected_writes
 want_root=root if persisted==0 else new if persisted==2 else (root[:512]+new[512:] if kind=='insert' else new[:512]+root[512:])
 if persisted==1:
  assert want_root[496:512]==want_root[512:528] and any(want_root[496:512])
  env2={**os.environ,'MFS_TEST_RECALC':'1','MFS_TRACE_READS':'1'}
  z=subprocess.run(cmd(p,0,3,0,0,0,0),cwd=d,env=env2,capture_output=True,text=True,timeout=30)
  assert z.returncode==0 and 'STATUS=e4' in z.stdout and 'writes=0 verified=0' in z.stdout,(name,z.stdout,z.stderr)
 # Compare whole image; no other bytes may change.
 at=33*512
 with before.open('rb') as a,p.open('rb') as b:
  pos=0
  while block:=a.read(1048576):
   if pos==0:block=block[:at]+want_root+block[at+1024:]
   assert b.read(len(block))==block,(name,pos)
   pos+=len(block)
  assert not b.read(1)
 print(name,want,'writes',order[:expected_writes], 'verified',expected_verified,'flush',expected_issued,'durable',expected_durable,'exact HDI',flush=True)
 if persisted==1 and (stage=='deny-second' or flush_fail==2):
  from recover import recover, recover_insert
  dst=d/'recovered.hdi'
  if kind=='insert':recover_insert(before,p,dst)
  else:recover(before,p,dst,slot)
  expected=root if kind=='insert' else new
  with dst.open('rb') as out:out.seek(at);assert out.read(1024)==expected
  assert sha(before)==sha(dst) if kind=='insert' else True
  # Require exact interrupted image; refuse an additional unrelated mutation.
  with p.open('r+b') as fw:fw.seek(100*512);fw.write(b'X')
  try:
   if kind=='insert':recover_insert(before,p,d/'wrong.hdi')
   else:recover(before,p,d/'wrong.hdi',slot)
  except ValueError:assert not (d/'wrong.hdi').exists()
  else:raise AssertionError('accepted unrelated mutation')
  print(name,'offline recovery PASS; unrelated modification refused',flush=True)
with tempfile.TemporaryDirectory(prefix='mfs-cross73-') as tmp:
 for kind,count,slot in [('insert',32,31),('insert',62,1),('delete',33,31),('delete',63,1)]:
  check(f'{kind}-{count}-{slot}',kind,count,slot)
 for kind in ('insert','delete'):
  for stage in ('deny-second','verify-first','verify-second'):
   check(f'{kind}-{stage}',kind,35,1,stage)
  for phase in (1,2):
   check(f'{kind}-flush-fail-{phase}',kind,35,1,'flush-fail',flush_fail=phase)
  check(f'{kind}-no-flush',kind,35,1,'unsupported',profile='40')
  check(f'{kind}-no-flush-preview',kind,35,1,'unsupported-preview',profile='40')
 check('insert-list-supported','insert',35,1,'list')
 check('insert-list-unsupported','insert',35,1,'unsupported-list',profile='40')
 for profile in ('00','10','d0','ff'):
  check('invalid-identify-'+profile,'insert',35,1,'unsupported',profile=profile)
 for status in ('ff','00','48','60'):
  check('flush-status-'+status,'insert',35,1,'flush-fail',flush_fail=1,flush_status=status)
 check('flush-timeout','delete',35,1,'flush-fail',flush_fail=1,timeout=True)
 check('trd-cross-refusal','insert',35,1,'trd-refusal',gaplen=1536,profile='40')
