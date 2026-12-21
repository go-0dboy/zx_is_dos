from pathlib import Path
import tempfile,hashlib,subprocess,os,re,json,concurrent.futures
r=Path(__file__).resolve().parent
base=r/'../stage11/boot.hdi'; original=r/'../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN'; rom=r/'experimental.rom'
src=r/'source.trd'
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
base_sha=sha(base);assert base_sha=='826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137'
assert sha(original)=='96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97'
cases=[
 ('missing_disk','', 'none',2,0),
 ('signals_missing','NO_IRQ_DRQ',src,1,0),
 ('early_irq','EARLY_IRQ',src,3,0),
 ('data_signals_missing','NO_DATA_SIGNALS',src,1,0),
 ('end_irq_missing','NO_END_IRQ',src,1,0),
 ('extra_drq','EXTRA_DRQ',src,4,0),
 ('busy_stuck','STUCK_BUSY',src,6,0),
 ('crc_first','CRC_FIRST',src,2,0),
 ('crc_track1','CRC_TRACK1',src,2,8),
 ('actual_128_byte','REAL_SHORT',src,3,0),
 ('actual_512_byte','REAL_LONG',src,4,0),
 ('missing_sector','NO_SECTOR',src,3,0),
]
def run(case):
 name,fault,floppy,reason,committed=case
 with tempfile.TemporaryDirectory(prefix='fault-',dir=r) as d:
  hdi=Path(d)/'clone.hdi';subprocess.run(['cp','--sparse=always',str(base),str(hdi)],check=True)
  env=dict(os.environ,LAB14_WRITE='YES',FDD_FAULT=fault,BOUND_LO='33283')
  log=subprocess.run([str(r/'copy-run'),str(original),str(rom),str(hdi),str(floppy),str(r/'probe.bin'),'2','0','1280'],cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=140)
  (r/'faults'/f'{name}.log').write_bytes(log.stdout)
  txt=log.stdout.decode()
  print(name,log.returncode,txt[-650:].replace('\n',' | '),flush=True)
  # Missing sector may end by controller RNF before the CPU's polling budget; or CPU timeout.
  actual=int(re.search(r'FDD_REASON=([a-f0-9]+)',txt)[1],16)
  assert log.returncode==0 and 'status=e7' in txt and 'SYSTEM_RAM_DIFF=0' in txt
  assert actual==reason or (name=='missing_sector' and actual==1),(name,actual,reason)
  assert 'HOST_WATCHDOG=0' in txt and 'BIOS_CALLS=0' in txt and 'write=0' in txt
  assert f'VERIFIED_SECTORS={committed} ' in txt
  assert [int(x) for x in re.findall(r'WRITE LBA=(\d+)',txt)]==list(range(33283,33283+committed))
  before=base_sha;after=sha(hdi)
  if committed:
   lo=(33283+1)*512;hi=lo+committed*512
   with base.open('rb') as f,hdi.open('rb') as g:
    while f.tell()<lo:
     n=min(lo-f.tell(),1024*1024);assert f.read(n)==g.read(n)
    f.seek(hi);assert g.read(committed*512)==src.read_bytes()[:committed*512]
    while True:
     x=f.read(1024*1024);y=g.read(1024*1024);assert x==y
     if not x:break
  else:assert before==after
  return name,dict(reason=actual,committed=committed,before=before,after=after,forced=int(re.search(r'FORCE=(\d+)',txt)[1]),max_steps=int(re.search(r'MAX_CALL_STEPS=(\d+)',txt)[1]))
(r/'faults').mkdir(exist_ok=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex: results=dict(ex.map(run,cases))
(r/'faults/results.json').write_text(json.dumps(results,indent=2))
assert sha(base)==base_sha
print(len(results),'cases PASS')
