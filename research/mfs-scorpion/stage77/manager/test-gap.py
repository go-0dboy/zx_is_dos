"""Full-image verification on synthetic HDI fixtures; no reference disk is modified."""
from pathlib import Path
import struct, subprocess, hashlib, re, json, os, sys
r=Path(__file__).resolve().parent
result=Path(os.environ.get('MFS_RESULTS',r/'results')); result.mkdir(exist_ok=True)
cap=16*32*980
def rec(t,start,n,name):return bytes([t])+struct.pack('<I',start)+b'\0'+struct.pack('<I',n)+name.encode().ljust(6,b' ')
pad=rec(4,34,990,'pad')
ref=rec(3,2307,512,'isdos')
def image(records, dirty=True):
 t=b''.join(records).ljust(1022,b'\0')+b'T\xaa'
 # HDI header per Xpeccy, MFS length from ProfROM geometry.
 h=bytearray(512);struct.pack_into('<6I',h,8,512,cap*512,512,32,16,cap//512)
 m=bytearray(512);m[446+4]=0x53;struct.pack_into('<II',m,454,32,((cap-32)//2048)*2048);m[510:]=b'\x55\xaa'
 return h,m,t
def create(p,records,dirty=True):
 h,m,t=image(records)
 with p.open('xb') as f:
  f.truncate((cap+1)*512);f.seek(0);f.write(h);f.write(m)
  f.seek(33*512);f.write(t)
  if dirty:f.seek(1025*512);f.write(bytes(range(256))*1024)
 return t
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(name,records,*,gap=1,typ=3,size=256,label='new',confirm=0,expected=(0,0),status='a6',write=0,table=None,start=None,end=None,chosen=(0,0),gaps=None,dirty=True,seed=b"",child=b""):
 if __name__=="__main__" and len(sys.argv)>1 and name not in sys.argv[1:]:return
 d=result/name;d.mkdir()
 p=d/'work.hdi';original=d/'orig.hdi';t=create(original,records,dirty)
 if seed:
  with original.open('r+b') as out:out.seek(1025*512);out.write(seed)
 subprocess.run(['cp','--sparse=always',str(original),str(p)],check=True)
 cmd=[str(r/'gap-run'),str(r/'creator.bin'),str(r/'base-common.bin'),str(p),str(gap),str(typ),str(size),label,str(confirm),str(expected[0]),str(expected[1]),str(write),str(r/"helper.bin"),str(chosen[0]),str(chosen[1]),str(r/"shared.bin")]
 q=subprocess.run(cmd,cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=30)
 log=q.stdout.decode();(d/'run.log').write_text(log)
 assert q.returncode==0,(name,q.returncode,log)
 m=re.search(r'STATUS=(\w+) start=(\d+) end=(\d+) writes=(\d+) verified=(\d+)',log)
 assert m and m[1]==status and int(m[4])==int(m[5])==(3 if child else int(bool(write))),(name,log)
 if gaps is not None:assert "GAPS="+str(len(gaps))+"".join(f" {a}:{b}" for a,b in gaps)+"\n" in log,(name,log)
 if start is not None:assert int(m[2])==start and int(m[3])==end,(name,log)
 with original.open('rb') as f,p.open('rb') as g:
  offset=0
  while data:=f.read(1024*1024):
   a=bytearray(data)
   if offset==0 and table is not None:a[33*512:35*512]=b''.join(table).ljust(1022,b'\0')+b'T\xaa'
   if offset==0 and child:a[1025*512:1027*512]=child
   assert g.read(len(data))==a,(name,offset)
   offset+=len(data)
  assert not g.read(1)
 print(name,log.splitlines()[-1],flush=True)
 p.unlink();original.unlink()
if __name__=='__main__':
 run('preview',[pad,ref],start=1024,end=1536)
 run('reuse-dirty',[pad,ref],confirm=1,expected=(1024,1536),status='a5',write=32,table=[pad,rec(3,1024,512,'new'),ref],start=1024,end=1536)
 run('stale',[pad,ref],confirm=1,expected=(1025,1537),status='ea')
 run('too-big',[pad,ref],size=768,status='e4')
 run('duplicate',[pad,ref],label='isdos',status='ea')
 run('no-hole',[pad,rec(3,1024,512,'isdos')],status='e4')
 run('normal-append',[pad,ref],gap=0,start=2819,end=3331)
 run('wrong-type',[pad,ref],typ=1,status='ea')
 run('bad-mode',[pad,ref],gap=4,status='ea')
 # Exact fit and carry into next 16-bit word.
 run('exact-fit',[pad,rec(3,1536,512,'isdos')],confirm=1,expected=(1024,1536),status='a5',write=32,table=[pad,rec(3,1024,512,'new'),rec(3,1536,512,'isdos')],start=1024,end=1536)
 long=rec(3,1024,64500,'long');high=rec(3,67000,512,'high')
 run('carry-65536',[pad,long,high],confirm=1,expected=(65524,66036),status='a5',write=32,table=[pad,long,rec(3,65524,512,'new'),high],start=65524,end=66036)
 left=[pad]+[rec(3,1024+i*512,512,f'd{i:02}') for i in range(30)]
 last=rec(3,1024+31*512,512,'last')
 run('cross-sector-preview-no-flush',left+[last],status='ea') # supported path: test-cross-root.py
 left.append(rec(3,1024+30*512,512,'d30'));last=rec(3,1024+32*512,512,'last')
 run('second-sector',left+[last],confirm=1,expected=(16896,17408),status='a5',write=33,table=left+[rec(3,16896,512,'new'),last],start=16896,end=17408)
 full=[pad]+[rec(3,2048+i*512,512,f'd{i:02}') for i in range(62)]
 run('full-root',full,status='ed')
 run('overlap',[pad,rec(3,1000,512,'bad')],status='e4')
 run('service-gap',[rec(3,1024,512,'isdos')],status='e4')
 run('earliest-fit',[pad,ref,rec(3,4000,512,'later')],start=1024,end=1536)

 run('list-two',[pad,ref,rec(3,4000,512,'later')],gap=2,confirm=1,gaps=[(1024,2307),(2819,4000)])
 run('list-empty',[pad,rec(3,1024,512,'isdos')],gap=2,gaps=[])
 run('select-second',[pad,ref,rec(3,4000,512,'later')],gap=3,chosen=(2819,4000),start=2819,end=3331)
 run('commit-second',[pad,ref,rec(3,4000,512,'later')],gap=3,chosen=(2819,4000),confirm=1,expected=(2819,3331),status='a5',write=32,table=[pad,ref,rec(3,2819,512,'new'),rec(3,4000,512,'later')])
 run('changed-hole-end',[pad,ref,rec(3,4001,512,'later')],gap=3,chosen=(2819,4000),confirm=1,expected=(2819,3331),status='e4')
 run('list-cross-sector',left+[last],gap=2,gaps=[(16896,17408)])
 changed=rec(3,2307,513,'isdos')
 run('stale-I',[pad,changed],gap=0,confirm=1,expected=(2819,3331),status='ea')
 run('stale-T',[pad,changed],gap=0,typ=1,confirm=1,expected=(2819,4102),status='ea')
 run('T-preview',[pad,ref],gap=0,typ=1,start=2819,end=4102)
 run('I-commit',[pad,ref],gap=0,confirm=1,expected=(2819,3331),status='a5',write=32,table=[pad,ref,rec(3,2819,512,'new')])
 run('dirty-I',[pad],gap=0,confirm=1,expected=(1024,1536),status='ec')
 run('dirty-T',[pad],gap=0,typ=1,confirm=1,expected=(1024,2307),status='ec')

 child=rec(1,1026,1281,'Disk01').ljust(1020,b'\0')+b'TRT\xaa'
 for n in (0,512,1024):
  run('H-replay-'+str(n),[pad,ref],gap=3,typ=1,chosen=(1024,2307),expected=(1024,2307),confirm=1,status='a5',write=1024,dirty=False,seed=child[:n],child=child,table=[pad,rec(1,1024,1283,'new'),ref])
 run('H-dirty-payload',[pad,ref],gap=3,typ=1,chosen=(1024,2307),expected=(1024,2307),confirm=1,status='ec',dirty=False,seed=child+b'X')
 run('H-torn',[pad,ref],gap=3,typ=1,chosen=(1024,2307),expected=(1024,2307),confirm=1,status='ec',dirty=False,seed=child[:9])
