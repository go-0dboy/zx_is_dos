from pathlib import Path
import tempfile,hashlib,subprocess,os,re,json,concurrent.futures
r=Path(__file__).resolve().parent
src=r/'../stage14/reproduced/disk01.hdi'; base=r/'../stage11/boot.hdi'
rom=r/'experimental.rom';original=r/'../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN';blank=r/'blank.trd';expected=r/'../stage14/source.trd'
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(src)=='5edeb8a32e8d6c8e91ac723346730b46d0aed8050b8272725ecb755bfb179471'
assert sha(base)=='826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137'
assert sha(blank)=='27525988ce1e5996c113c52eae127b806bedf0ec3c08d8a605c48889298d3a50'
cases=[
 # name, fault, protection, confirm, source, status, reason, writes, verified, modified
 ('preflight','',False,False,src,'a6',0,0,0,0),
 ('write_protect','',True,True,src,'e8',7,0,0,0),
 ('missing_destination','',False,True,src,'e7',2,0,0,0),
 ('bad_source_geometry','',False,True,base,'e7',0,0,0,0),
 ('destination_crc','CRC_FIRST',False,True,src,'e7',2,0,0,0),
 ('short_sector','REAL_SHORT',False,True,src,'e7',3,0,0,0),
 ('next_track_timeout','PRE_READ_TRACK1',False,True,src,'e7',1,16,8,4096),
 ('verify_mismatch','VERIFY_CORRUPT',False,True,src,'e9',0,16,0,4096),
]
def run(case):
 name,fault,protect,confirm,hdi,status,reason,writes,verified,modified=case
 before=sha(hdi)
 with tempfile.TemporaryDirectory(prefix='reverse-fault-',dir=r) as d:
  dest=Path(d)/'clone.trd';dest.write_bytes(blank.read_bytes())
  env=dict(os.environ,LAB15_FDD_WRITE='YES',FDD_FAULT=fault,BOUND_LO='33283')
  if protect:env['FDD_PROTECT']='1'
  else:env.pop('FDD_PROTECT',None)
  floppy='none' if name=='missing_destination' else str(dest)
  p=subprocess.run([str(r/'copy-run'),str(original),str(rom),str(hdi),floppy,str(r/'probe.bin'),'2','0','1' if confirm else '0'],env=env,cwd=r,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=140)
  txt=p.stdout.decode();(r/'faults'/f'{name}.log').write_text(txt)
  print(name,p.returncode,txt[-650:].replace('\n',' | '),flush=True)
  assert p.returncode==0 and f'status={status}' in txt and f'FDD_REASON={reason:02x}' in txt
  assert f'VERIFIED_SECTORS={verified} ' in txt and f'write={writes}\n' in txt and 'SYSTEM_RAM_DIFF=0' in txt and 'HOST_WATCHDOG=0' in txt
  assert re.search(r'ATA READ=\d+ IDENTIFY=1 WRITE=0 ',txt)
  assert sha(hdi)==before
  want=expected.read_bytes()[:modified]+blank.read_bytes()[modified:]
  assert dest.read_bytes()==want,(name,sha(dest))
  return name,dict(status=status,reason=reason,fdc_writes=writes,verified_hdd_sectors=verified,modified_bytes=modified,hdd_before=before,hdd_after=sha(hdi),floppy_after=sha(dest))
(r/'faults').mkdir(exist_ok=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:results=dict(ex.map(run,cases))
(r/'faults/results.json').write_text(json.dumps(results,indent=2))
print(len(results),'cases PASS')
