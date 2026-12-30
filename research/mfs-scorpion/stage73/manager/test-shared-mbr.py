"""Same strict MBR cases through actual Z80 creator/Recalc and Copy preflight."""
from pathlib import Path
import os, runpy, tempfile, struct, subprocess, re, sys
r=Path(__file__).resolve().parent
f=runpy.run_path(str(r/'test-gap.py'));create=f['create'];rec=f['rec'];pad=f['pad'];sha=f['sha'];cap=f['cap']
def e(t,l,n,flag=0):
 b=bytearray(16);b[0]=flag;b[4]=t;struct.pack_into('<II',b,8,l,n);return bytes(b)
mfs=e(0x53,32,20000);fat=e(0x0b,30000,20000)
tests=[
 ('valid',[mfs],'a6',True),
 ('valid-adjacent-fat32',[mfs,e(0x0c,20032,4096)],'a6',True),
 ('unused-type-zero',[mfs,e(0,30000,0xffffffff)],'a6',True),
 ('no-mfs',[fat],'e2',True),
 ('duplicate-mfs',[mfs,e(0x53,30000,1000)],'e2',True),
 ('unknown-type',[mfs,e(7,30000,1000)],'e2',True),
 ('bad-primary-flag',[e(0x53,32,20000,1)],'e2',True),
 ('overlap',[mfs,e(0x0b,10000,4000)],'e4',True),
 ('unsorted',[fat,mfs],'e4',True),
 ('before-lba32',[e(0x53,31,20000)],'e4',True),
 ('zero-length',[e(0x53,32,0)],'e4',True),
 ('past-capacity',[e(0x53,32,cap)],'e4',True),
 ('overflow',[e(0x53,32,0xffffffff)],'e4',True),
 ('bad-mbr-marker',[mfs],'e2',False),
]
with tempfile.TemporaryDirectory() as tmp:
 for name,entries,want,marker in tests:
  if len(sys.argv)>1 and name not in sys.argv[1:]:continue
  d=Path(tmp)/name;d.mkdir();p=d/'work.hdi'
  create(p,[pad,rec(1,1024,1283,'trd'),f['ref']],False)
  with p.open('r+b') as out:
   out.seek(512+446);out.write(b''.join(entries).ljust(64,b'\0')+(b'\x55\xaa' if marker else bytes(2)))
   out.seek(1025*512);out.write(rec(1,1026,1281,'Disk01').ljust(1020,b'\0')+b'TRT\xaa')
  before=sha(p)
  for mode,bin,envflag in [('recalc','creator.bin','MFS_TEST_RECALC'),('copy','copy.bin','MFS_TEST_COPY_PREFLIGHT')]:
   cmd=[str(r/'gap-run'),str(r/bin),str(r/'base-common.bin'),str(p),'0','0','0','','0','0','0','0',str(r/'helper.bin'),'0','0',str(r/'shared.bin')]
   q=subprocess.run(cmd,cwd=d,env={**os.environ,envflag:'1'},capture_output=True,text=True,timeout=30)
   result=re.search(r'STATUS=(\w+)',q.stdout)
   assert q.returncode==0 and result and result[1]==want and 'writes=0 verified=0' in q.stdout,(name,mode,q.stdout,q.stderr)
   assert sha(p)==before
   print(name,mode,want,'no writes; image identical',flush=True)
