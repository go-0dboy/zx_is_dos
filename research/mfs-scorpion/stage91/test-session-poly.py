"""Private cached-capacity path guards, and guest stop-on-ATA-failure."""
from pathlib import Path
import os,tempfile,subprocess,struct,hashlib,concurrent.futures,re
r=Path(__file__).resolve().parent
hdi=r.parent/'stage88/reference/pattern.hdi'
rom=r/'lab91-test.local'
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
before=sha(hdi)
with hdi.open('rb') as f:
    h=f.read(512);f.seek(73*512);pattern=f.read(512)
cap=struct.unpack_from('<I',h,20)[0]*struct.unpack_from('<I',h,24)[0]*struct.unpack_from('<I',h,28)[0]
def raw(name,capacity=cap,lba=72,iff=0,dest=0x9000,expect=0,reads=0):
    with tempfile.TemporaryDirectory() as tmp:
        env={**os.environ,'HALF':'4','CAP_LO':str(capacity&65535),'CAP_HI':str(capacity>>16),'IFF':str(iff),'DEST':str(dest)}
        q=subprocess.run([str(r/'transport-run'),str(rom),str(hdi),str(lba)],env=env,cwd=tmp,text=True,capture_output=True,timeout=120)
        assert q.returncode==0,(name,q.stdout,q.stderr)
        line=q.stdout.splitlines()[-1]
        assert f'A={expect:02x} CY={int(expect!=0)} ' in line and f'IX={capacity&65535:04x} IY={capacity>>16:04x} IFF={iff}/{iff}' in line and f'ATA_READ={reads} ATA_IDENTIFY=0 ' in line and 'UNEXPECTED=0 STUB=37927a' in line,(name,line)
        if expect==0:assert (Path(tmp)/'output.bin').read_bytes()==pattern
        print(name,'PASS',line,flush=True)
def fault(name,n,end):
    with tempfile.TemporaryDirectory() as tmp:
        env={**os.environ,'HALF':'0','IFF':'1','ID_CAP_FIXTURE':'1','FAIL_READ':str(n)}
        if end:env['FAIL_END']='1'
        q=subprocess.run([str(r/'validate-run'),str(rom),str(hdi),'0',str(r/'validator-poly.local')],env=env,cwd=tmp,text=True,capture_output=True,timeout=120)
        assert q.returncode==0,(name,q.stdout,q.stderr)
        line=q.stdout.splitlines()[-1]
        lbas=[int(i) for i in re.findall(r'ATA READ LBA=(\d+)',q.stdout)]
        assert lbas==[2,0,63,64,65,66][:n],(name,lbas)
        assert f'A={2 if n==1 else 6:02x} CY=1 ' in line and 'IFF=1/1' in line and f'ATA_READ={n} ATA_IDENTIFY=1 ' in line and 'UNEXPECTED=0 STUB=37927a' in line,(name,line)
        print(name,'PASS',line,flush=True)
cases=[('cached-read',dict(reads=1)),('cached-zero',dict(capacity=0,expect=3)),('cached-oversize',dict(capacity=0x10000001,expect=3)),('cached-boundary',dict(lba=cap,expect=3)),('cached-high-lba',dict(lba=0x10000000,expect=1)),('cached-IFF-on',dict(iff=1,expect=1)),('cached-wrap',dict(dest=0xff00,expect=1))]
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as p:
    jobs=[p.submit(raw,n,**kw) for n,kw in cases]+[p.submit(fault,f'fault-{n}-{"end" if end else "start"}',n,end) for n in (1,3,6) for end in (False,True)]
    for f in concurrent.futures.as_completed(jobs):f.result()
assert sha(hdi)==before
print('RESULT',len(jobs),'/',len(jobs))
