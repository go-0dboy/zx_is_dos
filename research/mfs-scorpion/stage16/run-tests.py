"""Reproduce autonomous writes on isolated Lab16 HDI clones and compare all bytes."""
from pathlib import Path
import tempfile,hashlib,subprocess,os,re,json,concurrent.futures,struct
r=Path(__file__).resolve().parent
base=r/'../stage14/reproduced/disk02.hdi'
rom=r/'../stage11/target.rom';original=r/'../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN'
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
base_sha=sha(base);assert base_sha=='beded5a7844d16afce418a45f440f2eef36a60c6a4711e2028a3c91fbb132e7e'
assert sha(rom)=='5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93'
assert sha(original)=='96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97'
def off(lba):return (lba+1)*512
def descriptor(t,start,length,name):
 return bytes([t])+struct.pack('<I',start)+b'\0'+struct.pack('<I',length)+name.encode().ljust(6,b' ')
def sector(p,lba):
 with p.open('rb') as f:f.seek(off(lba));return f.read(512)
root=sector(base,32)+sector(base,33)
def child(start,n):
 b=bytearray(1024)
 for i in range(n):b[16*i:16*(i+1)]=descriptor(1,start+2+i*1281,1281,f'Disk{i+1:02d}')
 b[-4:]=b'TRT\xaa'
 return bytes(b)
def root_patch(table,slot,t,start,length,name):
 b=bytearray(table);b[slot*16:(slot+1)*16]=descriptor(t,start,length,name)
 return 32+slot//32,bytes(b[(slot//32)*512:(slot//32+1)*512])
def planned_collection(table,slot,start,n,name):
 c=child(start,n);return [(start,c[:512]),(start+1,c[512:]),root_patch(table,slot,1,start,2+n*1281,name)]
def compare(before,after,patches):
 # full byte-for-byte comparison outside expected changed sectors
 with before.open('rb') as f,after.open('rb') as g:
  for lba,data in sorted(patches):
   pos=off(lba);assert f.tell()<=pos
   while f.tell()<pos:
    n=min(pos-f.tell(),1024*1024);assert f.read(n)==g.read(n)
   assert g.read(512)==data;f.seek(512,1)
  while True:
   a=f.read(1024*1024);b=g.read(1024*1024);assert a==b
   if not a:break
plan=planned_collection(root,3,35844,2,'lab16')
# case, edits, type,count,size,name, confirm, code, plan(actual allowed), committed, verified, injections
cases=[
 ('preflight',[],1,2,0,'lab16',0,'a6',[],[],0,{}),
 ('duplicate_name',[],1,2,0,'games',1,'ea',[],[],0,{}),
 ('bad_name',[],1,2,0,'la b',1,'ea',[],[],0,{}),
 ('zero_count',[],1,0,0,'lab16',1,'ea',[],[],0,{}),
 ('count_64',[],1,64,0,'lab16',1,'ea',[],[],0,{}),
 ('isdos_too_small',[],3,0,255,'lab16',1,'ea',[],[],0,{}),
 ('isdos_too_large',[],3,0,32768,'lab16',1,'ea',[],[],0,{}),
 ('bad_mbr',[(off(0)+510,b'\0\0')],1,2,0,'lab16',1,'e2',[],[],0,{}),
 ('bad_root_marker',[(off(33)+510,b'\0\0')],1,2,0,'lab16',1,'e5',[],[],0,{}),
 ('overlap',[(off(32)+33,struct.pack('<I',33279))],1,2,0,'lab16',1,'e4',[],[],0,{}),
 ('unknown_type',[(off(32)+32,b'\x77')],1,2,0,'lab16',1,'e4',[],[],0,{}),
 ('dirty_slot',[(off(32)+49,b'\x01')],1,2,0,'lab16',1,'e4',[],[],0,{}),
 ('dirty_candidate_last',[(off(38407)+511,b'\xff')],1,2,0,'lab16',1,'ec',[],[],0,{}),
 ('no_space',[(off(32)+38,struct.pack('<I',499744-33280))],1,2,0,'lab16',1,'e4',[],[],0,{}),
 ('reserved_lba58',[(off(32),bytes(1008))],1,2,0,'lab16',1,'e4',[],[],0,{}),
 ('ata_first',[],1,2,0,'lab16',1,'e8',[plan[0][0]],[],0,{'FAIL_WRITE':'1'}),
 ('ata_child_second',[],1,2,0,'lab16',1,'e8',[x[0] for x in plan[:2]],plan[:1],1,{'FAIL_WRITE':'2'}),
 ('ata_publish',[],1,2,0,'lab16',1,'e8',[x[0] for x in plan],plan[:2],2,{'FAIL_WRITE':'3'}),
 ('verify_child',[],1,2,0,'lab16',1,'e9',[plan[0][0]],plan[:1],0,{'FAIL_READBACK':'1'}),
 ('verify_publish',[],1,2,0,'lab16',1,'e9',[x[0] for x in plan],plan,2,{'FAIL_READBACK':'3'}),
]
# Exercise all 63 slots occupied: artificial read-only descriptor table, no real files in these spans.
full=b''.join(descriptor(4,1024+i,1,f'p{i:02d}') for i in range(63))+b'\0'*12+b'TRT\xaa'
cases.append(('root_full',[(off(32),full)],1,2,0,'lab16',1,'ed',[],[],0,{}))
# Exercise 32-bit carry when creating a child whose header is exactly LBA65536.
t=bytearray(root);t[48:64]=descriptor(4,35844,65534-35844,'fill')
p=planned_collection(t,4,65534,1,'cross')
cases.append(('cross_65536',[(off(32)+48,t[48:64])],1,1,0,'cross',1,'a5',[x[0] for x in p],p,3,{}))
# Exercise publication in second index sector. 29 artificial one-sector fillers; next slot=32.
t=bytearray(root)
for i in range(3,32):t[i*16:(i+1)*16]=descriptor(4,35844+i-3,1,f'f{i:02d}')
p=[root_patch(t,32,3,35844+29,512,'second')]
cases.append(('second_root_sector',[(off(32),t[:512])],3,0,256,'second',1,'a5',[33],p,1,{}))
def run(case):
 name,edits,typ,count,size,nm,confirm,status,schedule,patches,verified,inject=case
 with tempfile.TemporaryDirectory(prefix='test-',dir=r) as d:
  before=Path(d)/'before.hdi';after=Path(d)/'after.hdi'
  subprocess.run(['cp','--sparse=always',str(base),str(before)],check=True)
  with before.open('r+b') as f:
   for pos,val in edits:f.seek(pos);f.write(val)
  subprocess.run(['cp','--sparse=always',str(before),str(after)],check=True)
  env=dict(os.environ,LAB16_WRITE='YES',**inject)
  p=subprocess.run([str(r/'copy-run'),str(original),str(rom),str(after),str(r/'probe.bin'),str(typ),str(count),str(size),nm,str(confirm),*[str(x) for x in schedule]],env=env,cwd=r,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=140)
  txt=p.stdout.decode();(r/'tests'/f'{name}.log').write_text(txt)
  print(name,p.returncode,txt[-320:].replace('\n',' | '),flush=True)
  assert p.returncode==0 and f'status={status}' in txt and f'VERIFIED_WRITES={verified} ' in txt and 'SYSTEM_RAM_DIFF=0' in txt
  assert [int(x) for x in re.findall(r'WRITE LBA=(\d+)',txt)]==schedule
  if patches:compare(before,after,patches)
  else:assert sha(before)==sha(after)
  return name,dict(status=status,verified=verified,writes=schedule,committed=[x[0] for x in patches],before=sha(before),after=sha(after),input=[typ,count,size,nm,confirm],edits=[[i,bytes(v).hex()] for i,v in edits],patches=[[i,bytes(v).hex()] for i,v in patches],inject=inject)
if __name__=='__main__':
 (r/'tests').mkdir(exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:results=dict(ex.map(run,cases))
 (r/'tests/results.json').write_text(json.dumps(results,indent=2))
 assert sha(base)==base_sha
 print(len(results),'cases PASS')
