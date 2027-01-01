"""Original ProfROM route tests; CMOS fixture uses existing Xpeccy backend only.
No guest ROM or disk IO is patched. CD fixture moves the same authentic entries."""
from pathlib import Path
import hashlib, tempfile, os, sys, subprocess, zipfile,struct,runpy,concurrent.futures,re
r=Path(__file__).resolve().parent; ref=r.parent/'stage88/reference'
rom=ref/'profrom.local'; src=ref/'pattern.hdi'; archive=Path(sys.argv[1]).resolve()
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def make(p,data):
    assert p.suffix=='.hdi' # Xpeccy interprets extension; .local is raw.
    if p.exists() and p.read_bytes()!=data:raise ValueError('refuse overwrite '+str(p))
    p.write_bytes(data)
assert sha(rom)=='307e1099f34a8ad32bb21dc396d03070e7f2b4b67dbb7c9d24b91801992c6d45'
assert sha(src)=='a5624038751169da877c550af9b8fc8aa9ad19c92fa881764129cbe080816551'
base=bytearray(src.read_bytes())
base[1354*512:1355*512]=hashlib.shake_256(b'Lab89 second disk').digest(512)
ab=r/'two-patterns.hdi';make(ab,base)
cd=r/'cd-patterns.hdi'
t=bytearray(base[1536:2048]);t[44:88]=t[:44];t[:44]=bytes(44)
crc=runpy.run_path(str(r.parent/'stage86/build-lab86.py'))['crc']
struct.pack_into('<H',t,508,crc(t[:508]))
make(cd,base[:1536]+t+base[2048:])
empty=r/'unmounted.hdi';make(empty,zipfile.ZipFile(archive).read('images/collection-only.hdi'))
def run(name,img,drive=0,mode='direct',rtc=None,boot=None,expected=None,unmounted=False):
    d=r/'route-results'/name;d.mkdir(parents=True,exist_ok=True)
    env={**os.environ,'DRIVE':str(drive)}
    if boot is None:env['SELECT']='1'
    else:env.update(RTC_BOOT='255',BOOT_ONLY='1')
    if rtc is not None:env['RTC']=str(rtc)
    h=sha(img)
    q=subprocess.run([str(r/'route-run'),str(rom),str(img),'nemo',mode],cwd=d,env=env,capture_output=True,text=True,timeout=180)
    (d/'trace.log').write_text(q.stdout+q.stderr)
    assert not q.returncode,(name,q.stdout[-500:],q.stderr)
    if boot is not None:assert f'RTC_AFTER_BOOT={boot:02x} enabled=1' in q.stdout
    else:
        sel=re.search(r'SELECT drive=.*',q.stdout)[0];ret=re.search(r'RETURN .*',q.stdout)[0]
        cache=(d/'boot-bank8.bin').read_bytes()[0x25a4:0x25ba]
        if unmounted:
            assert cache[0]==0
            assert 'A=67 F=49' in sel and 'reads=1' in sel
            assert 'reads=0 fdc=1' in ret
            assert (d/'reference-output.bin').read_bytes()==bytes([204])*256
        else:
            assert 'reads=6' in sel and 'reads=1 fdc=0' in ret
            if mode=='public':assert 'BC=0000' in ret and 'pc=8003' in ret
            start=67 if expected==0 else 1348
            assert cache[0]==1 and struct.unpack_from('<II',cache,1)==(start,start+1280) and cache[21]==0x80
            p=73 if expected==0 else 1354
            assert (d/'reference-output.bin').read_bytes()==base[p*512:p*512+256]
            assert ('ATA cmd=20 SC=0a CYL=0000 HEAD=a1' if expected==0 else 'ATA cmd=20 SC=1f CYL=0001 HEAD=a5') in q.stdout
    assert sha(img)==h
    print(name,'PASS',re.search(r'RTC_AFTER_BOOT=.*' if boot is not None else r'RETURN .*',q.stdout)[0],flush=True)
cases=[
 ('direct-a',ab,0,'direct',None,None,0),('direct-b',ab,1,'direct',None,None,1),
 ('direct-c-empty',ab,2,'direct',None,None,None,True),('direct-d-empty',ab,3,'direct',None,None,None,True),
 ('public-a',ab,0,'public',0,None,0),('public-b',ab,1,'public',0,None,1),
 ('public-c',cd,2,'public',None,None,0),('public-d',cd,3,'public',None,None,1),
 ('boot-ab',ab,0,'direct',None,0x3f),('boot-cd',cd,0,'direct',None,0xff),('boot-empty',empty,0,'direct',None,0xff)
]
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    for f in [pool.submit(run,*case) for case in cases]:f.result()
assert sha(src)=='a5624038751169da877c550af9b8fc8aa9ad19c92fa881764129cbe080816551'
