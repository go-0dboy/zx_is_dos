from pathlib import Path
import tempfile,subprocess,hashlib,os,struct,re,json,concurrent.futures,shutil
r=Path(__file__).resolve().parent
original=r/'../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN';rom=r/'../stage11/target.rom';base=r/'../stage11/boot.hdi';source=r/'source.trd'
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(original)=='96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97'
assert sha(rom)=='5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93'
assert sha(base)=='826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137'
assert sha(source)=='8063fea5405be4c8dcdd3bcc0c0bacc3d2158f357e6a4350ddb621f503ef4a2c'
def off(n):return (n+1)*512
root=off(32);child=off(33280);mbr=off(0)
def u32(n):return struct.pack('<I',n)
def partition(t,begin,length):return bytes([0,0,1,0,t,0,1,0])+struct.pack('<II',begin,length)
with base.open('rb') as f:f.seek(root);tab=f.read(1024)
# name,status, edits, collection slot, disk slot, confirmed, injection, write count, verified, committed, watchdog
cases=[
 ('preflight','a6',[],2,0,False,{},0,0,0,0),
 ('fat32_adjacent','a6',[(mbr+462,partition(0x0c,499744,2016))],2,0,False,{},0,0,0,0),
 ('bad_mbr','e2',[(mbr+510,b'\0\0')],2,0,True,{},0,0,0,0),
 ('mbr_overlap','e4',[(mbr+462,partition(0x0c,499700,50))],2,0,True,{},0,0,0,0),
 ('mbr_duplicate','e2',[(mbr+462,partition(0x53,499744,16))],2,0,True,{},0,0,0,0),
 ('mbr_unknown','e2',[(mbr+462,partition(0x83,499744,16))],2,0,True,{},0,0,0,0),
 ('local_overlap','e4',[(root+33,u32(33279))],2,0,True,{},0,0,0,0),
 ('local_unsorted','e4',[(root,tab[16:32]+tab[:16])],2,0,True,{},0,0,0,0),
 ('local_unknown','e4',[(root+16,b'\x77')],2,0,True,{},0,0,0,0),
 ('local_overflow','e4',[(root+33,u32(0xfffffff0)),(root+38,u32(256))],2,0,True,{},0,0,0,0),
 ('child_overlap','e4',[(child+17,u32(34562))],2,0,True,{},0,0,0,0),
 ('child_bad_length','e4',[(child+6,u32(1280))],2,0,True,{},0,0,0,0),
 ('child_bad_marker','e6',[(child+1020,b'\0\0')],2,0,True,{},0,0,0,0),
 ('header_unknown','eb',[(off(33282),b'\x01')],2,0,True,{},0,0,0,0),
 ('invalid_slot','ea',[],63,0,True,{},0,0,0,0),
 ('not_collection','ea',[],1,0,True,{},0,0,0,0),
 ('empty_disk','ea',[],2,2,True,{},0,0,0,0),
 ('bad_source_geometry','e7',[],2,0,True,{'BAD_SOURCE':'1'},0,0,0,0),
 ('missing_source','HOST_GUARD',[],2,0,True,{'NO_SOURCE':'1'},0,0,0,0),
 ('write_error','e8',[],2,0,True,{'FAIL_WRITE':'9'},9,8,8,0),
 ('verify_error','e9',[],2,0,True,{'FAIL_READBACK':'2'},2,1,2,0),
 ('disk02_selected','e8',[],2,1,True,{'FAIL_WRITE':'2','BOUND_LO':'34564'},2,1,1,0),
]
source_bytes=source.read_bytes()
def compare(before,after,lo,count):
 # Verify ALL bytes, not just changed-sector hashes.
 with before.open('rb') as f,after.open('rb') as g:
  remaining=off(lo)
  while remaining:
   n=min(remaining,1024*1024);assert f.read(n)==g.read(n);remaining-=n
  assert g.read(count*512)==source_bytes[:count*512]
  f.seek(count*512,1)
  while True:
   a=f.read(1024*1024);b=g.read(1024*1024);assert a==b
   if not a:break
def run(case):
 name,status,edits,cs,ds,confirmed,inject,writes,verified,committed,watchdog=case
 d=r/'tests'/name;d.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(prefix='lab13-'+name+'-',dir=r) as tmp:
  tmp=Path(tmp);before=tmp/'before.hdi';after=tmp/'after.hdi'
  subprocess.run(['cp','--sparse=always',str(base),str(before)],check=True)
  with before.open('r+b') as f:
   for pos,val in edits:f.seek(pos);f.write(val)
  subprocess.run(['cp','--sparse=always',str(before),str(after)],check=True)
  floppy=source
  if inject.get('BAD_SOURCE'):
   floppy=tmp/'invalid.trd';b=bytearray(source_bytes);b[0x8e3]=0x17;floppy.write_bytes(b)
  if inject.get('NO_SOURCE'):floppy='none'
  env=dict(os.environ,**inject);env["LAB13_WRITE"]="YES" if confirmed else "NO"
  p=subprocess.run([str(r/'copy-run'),str(original),str(rom),str(after),str(floppy),str(r/'probe.bin'),str(cs),str(ds),str(1280 if confirmed else 0)],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=100)
  (d/'run.log').write_bytes(p.stdout);log=p.stdout.decode()
  if status=='HOST_GUARD':
   assert p.returncode==95 and 'BIOS touched protected code/state RAM 9fff' in log and 'ATA_WRITE=0' in log
   assert 'WRITE LBA=' not in log
  else:
   assert p.returncode==0,(name,p.returncode,p.stdout[-1000:])
   assert f'status={status}' in log,(name,log[-1500:])
   assert f'VERIFIED_SECTORS={verified} ' in log and f'HOST_WATCHDOG={watchdog} ' in log
   assert f'WRITE={writes} ' in log and 'FDC commands=' in log and 'write=0' in log
  lo=int(inject.get('BOUND_LO','33283'));actual=[int(x) for x in re.findall(r'WRITE LBA=(\d+)',log)]
  assert actual==list(range(lo,lo+writes)),(name,actual)
  if committed:compare(before,after,lo,committed)
  else:assert sha(before)==sha(after),(name,sha(before),sha(after))
  assert sha(source)=='8063fea5405be4c8dcdd3bcc0c0bacc3d2158f357e6a4350ddb621f503ef4a2c'
  result={'status':status,'collection_slot':cs,'disk_slot':ds,'confirmed':confirmed,'writes':writes,'verified':verified,'committed':committed,'watchdog':watchdog,'before_sha256':sha(before),'after_sha256':sha(after),'injection':inject,'changes':[[p,v.hex()] for p,v in edits]}
  print(name,result,flush=True)
  return name,result
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:results=dict(ex.map(run,cases))
 (r/'tests/results.json').write_text(json.dumps(results,indent=2))
 assert sha(base)=='826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137'
 print(f'{len(results)} cases PASS')
