"""Z80 diagnostic tests; no mounted data is read and no public TR-DOS hook."""
from pathlib import Path
import os,sys,tempfile,subprocess,re,hashlib,concurrent.futures,runpy,struct
r=Path(__file__).resolve().parent
img=r.parent/'stage88/reference/pattern.hdi';rom=r/'lab89-test.local'
crc=runpy.run_path(str(r.parent/'stage86/build-lab86.py'))['crc']
def sha(p):
    return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
original=sha(img)
raw=img.read_bytes()
def run(name,*,drive=0,dest=0x9000,sp=0x8ff0,iff=0,missing=False,mutation=None,cd=False,expect=0,lba=67,reads=1,ident=1,compare=True):
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'test.hdi'; src=img
        table=bytearray(raw[1536:2048])
        if cd:
            src=r/'cd-patterns.hdi'
            with src.open('rb') as stream:stream.seek(1536);table=bytearray(stream.read(512))
        if mutation:
            if mutation=='bad-crc':table[508]^=1
            elif mutation=='marker':table[510]=0
            elif mutation=='invalid-size':table[7]=6
            elif mutation=='bad-lba':table[4]=0x10
            elif mutation=='zero-lba':table[1:5]=bytes(4)
            elif mutation=='empty-tail':table[22*2+12]=1
            elif mutation=='mount-off':table[5]=0
            else:raise ValueError(mutation)
            if mutation!='bad-crc':struct.pack_into('<H',table,508,crc(table[:508]))
            p.write_bytes(raw[:1536]+table+raw[2048:]);src=p
        h=sha(src)
        env={**os.environ,'HALF':str(drive),'DEST':str(dest),'SP':str(sp),'IFF':str(iff)}
        q=subprocess.run([str(r/'select-run'),str(rom),'-' if missing else str(src),'0'],cwd=tmp,env=env,text=True,capture_output=True,timeout=180)
        assert q.returncode==0,(name,q.stdout,q.stderr)
        line=q.stdout.splitlines()[-1]
        assert f'A={expect:02x} CY={int(expect not in (0,4))} ' in line and f'SP={sp:04x} IX=1234 IY=5c3a IFF={iff}/{iff} ' in line,(name,line)
        assert f'ATA_READ={reads} ATA_IDENTIFY={ident} ' in line and 'UNEXPECTED=0 STUB=37927a' in line and 'FDC=0 ' in line,(name,line)
        g=re.search(r'GATES=(\d+)/(\d+)',line);assert g[1]==g[2],(name,line)
        assert [int(i) for i in re.findall(r'ATA READ LBA=(\d+)',q.stdout)]==[2]*reads
        if expect==0:assert f'LBA={lba:08x} ' in line,(name,line)
        if compare:
            out=(Path(tmp)/'output.bin').read_bytes()
            assert out==(table if reads==1 else bytes([0xcc])*512),(name,out[:32].hex())
        assert sha(src)==h
        print(name,'PASS',line,flush=True)
cases=[
 ('A',{}),('B',{'drive':1,'lba':1348}),('C-empty',{'drive':2,'expect':4}),('D-empty',{'drive':3,'expect':4}),
 ('C-mounted',{'drive':2,'cd':True}),('D-mounted',{'drive':3,'cd':True,'lba':1348}),
 ('last-512',{'dest':0xfe00}),('wrap-buffer',{'dest':0xff00,'expect':1,'reads':0,'ident':0,'compare':False}),
 ('screen',{'dest':0x4000}),('paged',{'dest':0xc000}),('former-failure',{'sp':0x89f0,'iff':1}),
 ('bad-crc',{'mutation':'bad-crc','expect':5}),('bad-marker',{'mutation':'marker','expect':5}),('bad-size',{'mutation':'invalid-size','expect':5}),('bad-lba',{'mutation':'bad-lba','expect':5}),('zero-lba',{'mutation':'zero-lba','expect':5}),('empty-tail',{'drive':2,'mutation':'empty-tail','expect':5}),('mount-off',{'mutation':'mount-off','expect':5}),
 ('no-hdd',{'missing':True,'expect':2,'reads':0,'ident':0}),
 ('bad-drive',{'drive':4,'expect':1,'reads':0,'ident':0}),
 ('overlap-stack',{'sp':0x91f0,'expect':1,'reads':0,'ident':0,'compare':False}),
 ('overlap-stub',{'dest':0x5c00,'expect':1,'reads':0,'ident':0,'compare':False}),
 ('rom-buffer',{'dest':0x3e00,'expect':1,'reads':0,'ident':0,'compare':False}),
]
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    for f in [pool.submit(run,n,**kw) for n,kw in cases if len(sys.argv)==1 or n in sys.argv[1:]]:f.result()
 assert sha(img)==original
 print('HDI unchanged',original,flush=True)
