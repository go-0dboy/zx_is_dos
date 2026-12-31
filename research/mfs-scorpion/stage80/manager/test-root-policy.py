"""Compare existing and refactored root/child validation; no guest writes."""
from pathlib import Path
import os,runpy,tempfile,subprocess,re,sys
r=Path(__file__).resolve().parent
f=runpy.run_path(str(r/'test-gap.py'));create=f['create'];rec=f['rec'];pad=f['pad'];sha=f['sha']
old=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else None
collection=rec(1,1024,2564,'trd')
disk=rec(1,1026,1281,'Disk01')
nextdisk=rec(1,2307,1281,'Disk02')
tail=rec(3,3588,512,'isdos')
empty=bytes(16);inactive=bytes([0])+tail[1:]
badlen=rec(1,2307,1280,'Disk02')
cases=[
 ('valid',[pad,collection,tail],[disk,nextdisk],'a6','a6'),
 ('root-system',[pad,collection,rec(0x83,3588,512,'system')],[disk,nextdisk],'a6','a6'),
 ('root-pad',[pad,collection,rec(4,3588,512,'pad2')],[disk,nextdisk],'a6','a6'),
 ('root-trd',[pad,collection,rec(1,3588,1283,'trd2')],[disk,nextdisk],'e5','a6'),
 ('root-unknown',[pad,collection,rec(7,3588,512,'bad')],[disk,nextdisk],'e4','e4'),
 ('root-overlap',[pad,collection,rec(3,3500,512,'bad')],[disk,nextdisk],'e4','e4'),
 ('root-hole',[pad,collection,empty,tail],[disk,nextdisk],'e4','a6'),
 ('root-inactive-metadata',[pad,collection,inactive,tail],[disk,nextdisk],'e4','a6'),
 ('root-zero-length',[pad,collection,rec(3,3588,0,'bad')],[disk,nextdisk],'e4','e4'),
 ('child-unknown',[pad,collection,tail],[disk,rec(3,2307,1281,'bad')],'e4','e4'),
 ('child-wrong-length',[pad,collection,tail],[disk,badlen],'e4','e4'),
 ('child-overlap',[pad,collection,tail],[disk,rec(1,2306,1281,'bad')],'e4','e4'),
 ('child-inactive-metadata',[pad,collection,tail],[disk,bytes([0])+nextdisk[1:]],'a6','a6'),
 ('child-boundary',[pad,collection,tail],[disk,rec(1,2308,1281,'bad')],'e4','e4'),
]
with tempfile.TemporaryDirectory() as tmp:
 for name,root,child,recalc,copy in cases:
  d=Path(tmp)/name;d.mkdir();p=d/'work.hdi'
  create(p,root,False)
  with p.open('r+b') as out:
   if name=='root-system':out.seek(512+446);out.write(b'\x80')
   out.seek(1025*512);out.write(b''.join(child).ljust(1020,b'\0')+b'TRT\xaa')
  before=sha(p)
  for mode,exe,want in [('recalc','creator.bin',recalc),('copy','copy.bin',copy)]:
   vals=[]
   for impl in ([old,r] if old and mode=='copy' else [r]):
    cmd=[str(impl/'gap-run'),str(impl/exe),str(impl/'base-common.bin'),str(p),'0','0','0','','0','0','0','0',str(impl/'helper.bin'),'0','0',str(impl/'shared.bin')]
    envflag='MFS_TEST_RECALC' if mode=='recalc' else 'MFS_TEST_COPY_PREFLIGHT'
    q=subprocess.run(cmd,cwd=d,env={**os.environ,envflag:'1'},capture_output=True,text=True,timeout=30)
    result=re.search(r'STATUS=(\w+) start=(\d+) end=(\d+) writes=0 verified=0 read=(\d+) identify=(\d+)',q.stdout)
    assert q.returncode==0 and result and result[1]==want,(name,mode,impl,q.stdout,q.stderr)
    vals.append(result.groups())
    assert sha(p)==before
   assert len(set(vals))==1,(name,mode,vals)
   print(name,mode,want,'no writes; image identical'+('; matches old Copy' if old and mode=='copy' else ''),flush=True)
