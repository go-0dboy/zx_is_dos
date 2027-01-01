"""Read-only diagnostic tests; no MFS routing or write support is implied."""
from pathlib import Path
import os,sys,tempfile,subprocess,re,hashlib,concurrent.futures
r=Path(__file__).resolve().parent
rom=r/'lab88-test.local';hdi=r/'reference/pattern.hdi'
h0=hashlib.file_digest(hdi.open('rb'),'sha256').hexdigest()
with hdi.open('rb') as f:f.seek(73*512);pattern=f.read(512)
def run(name,*,half=0,dest=0x9000,sp=0x8ff0,iff=0,lba=72,missing=False,profile=None,id_lba=None,fault=None,expect=0,reads=1,ident=1,compare=True):
    with tempfile.TemporaryDirectory() as tmp:
        env={**os.environ,'HALF':str(half),'DEST':str(dest),'SP':str(sp),'IFF':str(iff)}
        if profile is not None:env['ID106']=str(profile)
        if id_lba is not None:env['ID_LBA']=str(id_lba)
        if fault is not None:env['FAULT_STAGE']=str(fault)
        q=subprocess.run([str(r/'transport-run'),str(rom),'-' if missing else str(hdi),str(lba)],cwd=tmp,env=env,text=True,capture_output=True,timeout=120)
        assert q.returncode==0,(name,q.stdout,q.stderr)
        line=q.stdout.splitlines()[-1]
        assert f'A={expect:02x} CY={int(expect!=0)} ' in line and f'SP={sp:04x} IX=1234 IY=5c3a IFF={iff}/{iff} ' in line,(name,line,q.stdout)
        assert f'ATA_READ={reads} ATA_IDENTIFY={ident} ' in line and 'UNEXPECTED=0 STUB=37927a' in line and 'FDC=0 ' in line,(name,line)
        g=re.search(r'GATES=(\d+)/(\d+)',line);assert g[1]==g[2],(name,line)
        out=(Path(tmp)/'output.bin').read_bytes()
        if compare:assert out==(pattern[half*256:(half+1)*256] if not expect else bytes([0xcc])*256),(name,out[:32].hex())
        print(name,'PASS',line,flush=True)
cases=[
 ('even',{}),('odd',{'half':1}),('screen',{'dest':0x4000}),('low-ram',{'dest':0x7000}),('paged-ram',{'dest':0xc000}),('last-256',{'dest':0xff00}),('former-stack-failure',{'sp':0x89f0,'half':1}),('iff-enabled',{'iff':1}),
 ('bad-half',{'half':2,'expect':1,'reads':0,'ident':0}),('bad-high-lba',{'lba':0x10000000,'expect':1,'reads':0,'ident':0}),('out-of-capacity',{'lba':129024,'expect':3,'reads':0}),('4kn-profile',{'profile':0x50,'expect':3,'reads':0}),('no-hdd',{'missing':True,'expect':2,'reads':0,'ident':0}),
 ('no-lba-profile',{'id_lba':0,'expect':3,'reads':0}),
 ('read-start-error',{'fault':1,'expect':2}),
 ('identify-end-error',{'fault':2,'expect':2,'reads':0}),
 ('read-end-error',{'fault':3,'expect':2,'compare':False}),
 ('overlap-stub',{'dest':0x5cb0,'expect':1,'reads':0,'ident':0,'compare':False}),
 ('destination-rom',{'dest':0x3e00,'expect':1,'reads':0,'ident':0,'compare':False}),
 ('overlap-stack',{'sp':0x90f0,'expect':1,'reads':0,'ident':0,'compare':False}),
]
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    for f in [pool.submit(run,n,**kw) for n,kw in cases if len(sys.argv)==1 or n in sys.argv[1:]]:f.result()
 assert hashlib.file_digest(hdi.open('rb'),'sha256').hexdigest()==h0
 print('HDI unchanged',h0)
