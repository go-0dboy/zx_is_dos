"""Regression of the old Lab88 half-sector ABI in the extended transport."""
from pathlib import Path
import runpy,concurrent.futures,os
r=Path(__file__).resolve().parent
p=runpy.run_path(str(r.parent/'stage88/test-transport.py'))
run=p['run'];run.__globals__['rom']=r/'lab90-test.local'
run.__globals__['r']=r
os.environ['ID_CAP_FIXTURE']='1'
cases=[(n,kw) for n,kw in p['cases'] if n in (
    'even','odd','former-stack-failure','iff-enabled','bad-half','4kn-profile','no-hdd','read-end-error')]
for n,kw in cases:
    if n=='bad-half':kw['half']=4
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    for f in [pool.submit(run,n,**kw) for n,kw in cases]:f.result()

# Direct byte-for-byte full sector and IDENTIFY capacity.
import tempfile,subprocess,struct,hashlib
hdi=r.parent/'stage88/reference/pattern.hdi'
before=hashlib.file_digest(hdi.open('rb'),'sha256').hexdigest()
with hdi.open('rb') as stream:
    header=stream.read(512)
    stream.seek(73*512);pattern=stream.read(512)
cap=struct.unpack_from('<I',header,20)[0]*struct.unpack_from('<I',header,24)[0]*struct.unpack_from('<I',header,28)[0]
# HDI layout: 20 sectors/track, 24 heads, 28 cylinders.
for mode,expected,reads in [(2,pattern,1),(3,struct.pack('<I',cap),0)]:
    with tempfile.TemporaryDirectory() as tmp:
        env={**os.environ,'HALF':str(mode),'DEST':'36864','SP':'36848'}
        q=subprocess.run([str(r/'transport-run'),str(r/'lab90-test.local'),str(hdi),'72'],cwd=tmp,env=env,text=True,capture_output=True,timeout=120)
        assert q.returncode==0 and 'A=00 CY=0' in q.stdout and f'ATA_READ={reads} ATA_IDENTIFY=1 ' in q.stdout and 'UNEXPECTED=0 STUB=37927a' in q.stdout,q.stdout
        actual=(Path(tmp)/'output.bin').read_bytes();assert actual==expected,(mode,actual.hex(),expected.hex())
        print('full-sector' if mode==2 else 'capacity', 'PASS',q.stdout.splitlines()[-1],flush=True)
assert hashlib.file_digest(hdi.open('rb'),'sha256').hexdigest()==before
