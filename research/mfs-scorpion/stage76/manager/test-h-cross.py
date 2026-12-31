"""Direct Z80 test of ordered H child publication and exact offline rollback."""
from pathlib import Path
import os,re,runpy,subprocess,tempfile,sys
from recover import recover_h
r=Path(__file__).resolve().parent
f=runpy.run_path(str(r/'test-gap.py'))
create,rec,pad,sha=(f[k] for k in ('create','rec','pad','sha'))
create.__globals__['cap']=40960
def table(rows):return b''.join(rows).ljust(1022,b'\0')+b'T\xaa'
def check(name,stage='full',count=1,slot=1,rows_count=35,profile='50',phase=0,seed=0):
 if len(sys.argv)>1 and name not in sys.argv[1:]:return
 d=Path(tmp)/name;d.mkdir();before=d/'before.hdi';work=d/'work.hdi'
 length=2+1281*count;gap=length+253;start=1024+(slot-1)*512;end=start+length
 old=[pad]+[rec(3,1024+(i-1)*512+(gap if i>=slot else 0),512,f'd{i:02}') for i in range(1,rows_count)]
 root=table(old);new=table(old[:slot]+[rec(1,start,length,'new')]+old[slot:])
 child=b''.join(rec(1,start+2+1281*i,1281,f'Disk{i+1:02d}') for i in range(count)).ljust(1020,b'\0')+b'TRT\xaa'
 create(before,old,False)
 with before.open('r+b') as fw:
  if seed:fw.seek((start+1)*512);fw.write(child[:seed])
  if stage=='dirty':fw.seek((start+3)*512);fw.write(b'X')
  if stage=='wrong-meta':fw.seek((start+1)*512);fw.write(b'X')
 subprocess.run(['cp','--sparse=always',str(before),str(work)],check=True)
 order=[start,start+1,33,32]
 env={**os.environ,'MFS_FLUSH_PROFILE':profile,'MFS_TEST_TRD_COUNT':str(count)}
 passive=stage in ('preview','list','unsupported','unsupported-list','stale')
 if not passive:env['MFS_H_ORDER']=','.join(map(str,order))
 if stage=='flush-fail':env.update(MFS_DENY_FLUSH=str(phase),MFS_SIM_POWERLOSS='1')
 if stage=='deny':env['MFS_DENY_WRITE']=str(phase)
 if stage=='verify':env['MFS_DENY_VERIFY']=str(phase)
 confirm=stage not in ('preview','list','unsupported-list')
 mode=2 if stage in ('list','unsupported-list') else 3
 cmd=[str(r/'gap-run'),str(r/'creator.bin'),str(r/'base-common.bin'),str(work),str(mode),'1','256','new',str(int(confirm)),str(start+int(stage=='stale')),str(end),str(0 if passive else start),str(r/'helper.bin'),str(start),str(start+gap),str(r/'shared.bin')]
 q=subprocess.run(cmd,cwd=d,env=env,capture_output=True,text=True,timeout=90)
 log=q.stdout+q.stderr
 expected={'full':'a5','preview':'a6','list':'a6','unsupported':'ea','unsupported-list':'a6','stale':'ea','dirty':'ec','wrong-meta':'ec','flush-fail':'e8','deny':'e8','verify':'e9'}[stage]
 writes=4 if stage=='full' else phase if stage in ('flush-fail','verify') else phase-1 if stage=='deny' else 0
 verified=writes-int(stage=='verify');issued=verified;durable=issued-int(stage=='flush-fail');persisted=durable if stage=='flush-fail' else writes
 assert q.returncode==0 and f'STATUS={expected}' in log and f'writes={writes} verified={verified}' in log,(name,log[-3000:])
 assert [int(x) for x in re.findall(r'^WRITE LBA=(\d+)',log,re.M)]==order[:writes],(name,log)
 assert f'FLUSH issued={issued} durable={durable}' in log,(name,log)
 if stage=='list':assert f'GAPS=1 {start}:{start+gap}' in log,(name,log)
 if stage=='unsupported-list':assert 'GAPS=0\n' in log,(name,log)
 patches=dict(zip([(x+1)*512 for x in order],[child[:512],child[512:],new[512:],new[:512]]))
 patches=dict(list(patches.items())[:persisted])
 with before.open('rb') as a,work.open('rb') as b:
  off=0
  while block:=a.read(1048576):
   x=bytearray(block)
   for pos,data in patches.items():
    if off<=pos<off+len(x):x[pos-off:pos-off+512]=data
   assert b.read(len(x))==x,(name,off)
   off+=len(x)
  assert not b.read(1)
 if 1<=persisted<=3 and seed==0:
  out=d/'recovered.hdi';recover_h(before,work,out,slot,count);assert sha(out)==sha(before)
  # Exact recovery rejects unrelated change and does not create output.
  if persisted==3:
   # A published second sector with duplicated boundary descriptor must refuse Recalc.
   query=cmd.copy();query[4]='0';query[8]='0';query[9]='0';query[10]='0';query[11]='0'
   q=subprocess.run(query,cwd=d,env={**os.environ,'MFS_TEST_RECALC':'1'},capture_output=True,text=True,timeout=30)
   assert q.returncode==0 and 'STATUS=e4' in q.stdout and 'writes=0 verified=0' in q.stdout,(name,q.stdout,q.stderr)
   with work.open('r+b') as w:w.seek(100*512);w.write(b'X')
   bad=d/'refused.hdi'
   try:recover_h(before,work,bad,slot,count)
   except ValueError:assert not bad.exists()
   else:raise AssertionError('accepted unrelated change')
 elif persisted==4:
  try:recover_h(before,work,d/'refused.hdi',slot,count)
  except ValueError:assert not (d/'refused.hdi').exists()
  else:raise AssertionError('accepted published collection')
 print(name,expected,'writes',order[:writes],'verified',verified,'flush',issued,'durable',durable,'exact HDI',flush=True)
with tempfile.TemporaryDirectory(prefix='mfs-h76-') as tmp:
 check('H-full')
 check('H-boundary-two-disks',count=2,slot=31,rows_count=62)
 check('H-preview','preview')
 check('H-list','list')
 check('H-unsupported','unsupported',profile='40')
 check('H-list-unsupported','unsupported-list',profile='40')
 check('H-stale','stale')
 check('H-dirty','dirty')
 check('H-wrong-meta','wrong-meta')
 check('H-replay-one',seed=512)
 check('H-replay-two',seed=1024)
 for i in range(1,5):check(f'H-flush-{i}','flush-fail',phase=i)
 for i in (1,3,4):check(f'H-deny-{i}','deny',phase=i)
 for i in (2,3,4):check(f'H-verify-{i}','verify',phase=i)
