"""Boot active MFS only, including a decoy earlier KAY, failure and legacy paths."""
from pathlib import Path
import os,tempfile,subprocess,hashlib
r=Path(__file__).resolve().parent
orig=Path(os.environ['LAB49_ROM512']).resolve();rom=Path(os.environ['MFS_ROM512']).resolve()
ref=Path(os.environ['LAB57_BOOT_HDI']).resolve();kernel=Path(os.environ['LAB57_KERNEL']).resolve()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
with tempfile.TemporaryDirectory() as tmp:
 root=Path(tmp);target=root/'rom64';target.write_bytes(rom.read_bytes()[:65536])
 with ref.open('rb') as f:f.seek(1025*512);header=f.read(512)
 for name,patches,expected,verify in [
  ('selected-decoy',[(513*512,header)],'BOOT_TRACE selected=1 refused=0 legacy=0',True),
  ('inactive',[(512+446,b'\x00'),(33*512+16,b'\x03')],'BOOT_TRACE selected=0 refused=1 legacy=0',False),
  ('mismatch',[(512+446,b'\x00')],'BOOT_TRACE selected=0 refused=1 legacy=0',False),
  ('bad-kay',[(1025*512+125,b'XXX')],'BOOT_TRACE selected=0 refused=1 legacy=0',False),
  ('legacy',[(512+450,b'\x00')],'BOOT_TRACE selected=0 refused=0 legacy=1',True),
  ('no-hdd',None,'BOOT_TRACE selected=0 refused=1 legacy=0',False),
 ]:
  d=root/name;d.mkdir();hdi=d/'test.hdi'
  if patches is not None:
   subprocess.run(['cp','--sparse=always',ref,hdi],check=True)
   with hdi.open('r+b') as f:
    for off,data in patches:f.seek(off);f.write(data)
   before=sha(hdi)
  env={**os.environ,'BASE_ROM':str(orig),'EXPECTED_KERNEL':str(kernel),'MGR_PAYLOAD':str(r/'manager/copy.bin'),'GUARD':'1','CHECK_REGION':'1','NATIVE_SEQUENCE':'1','MFS_ROM_SLOT':'0'}
  if verify:env['VERIFY']='1'
  q=subprocess.run([r/'preserve-run',target,'15','0',hdi if patches is not None else 'none','e'],cwd=d,env=env,capture_output=True,text=True,timeout=120)
  assert q.returncode==0 and expected in q.stdout and 'ATA_WRITES=0' in q.stdout,(name,q.stdout[-3000:],q.stderr)
  if verify:assert 'STAGE seen=1 diff=0' in q.stdout
  else:assert 'STAGE seen=0' in q.stdout
  if name=='selected-decoy':assert 'MFS_BOOT cylinder=2' in q.stdout
  if patches is not None:assert sha(hdi)==before
  print(name,expected, 'kernel verified' if verify else 'no kernel loaded',flush=True)
