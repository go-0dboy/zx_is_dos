"""Reproduce the original ROM experiment without changing the source archives."""
from pathlib import Path
import sys, zipfile, hashlib, subprocess, os
r=Path(__file__).resolve().parent
ref=r/'reference'; ref.mkdir(exist_ok=True)
def sha(p):
    return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def install(z,name,dest,h):
    data=zipfile.ZipFile(z).read(name)
    if hashlib.sha256(data).hexdigest()!=h:raise ValueError('wrong reference '+name)
    if dest.exists() and sha(dest)!=h:raise ValueError('refusing to overwrite '+str(dest))
    dest.write_bytes(data)
rom=ref/'profrom.local'; img=ref/'local.hdi'
install(sys.argv[1],'ProfRomZS256_v4n.rom',rom,'307e1099f34a8ad32bb21dc396d03070e7f2b4b67dbb7c9d24b91801992c6d45')
install(sys.argv[2],'images/local.hdi',img,'5bd58e85399a8ed2e62206b55e94fe7627a1b7e250f588368320ad0f8a65002d')
pattern=hashlib.shake_256(b'Lab88 reference pattern').digest(512)
p=ref/'pattern.hdi'
data=bytearray(img.read_bytes());data[73*512:74*512]=pattern
h=hashlib.sha256(data).hexdigest()
assert h=='a5624038751169da877c550af9b8fc8aa9ad19c92fa881764129cbe080816551'
if p.exists() and sha(p)!=h:raise ValueError('refusing to overwrite pattern')
p.write_bytes(data)
for i,n in enumerate(('even','odd')):
    d=ref/('pattern-'+n);d.mkdir(exist_ok=True)
    q=subprocess.run([str(r/'reference-api'),str(rom),str(p),'nemo','direct'],cwd=d,env={**os.environ,'SECTOR':str(8+i)},check=True,capture_output=True,text=True,timeout=120)
    (d/'trace.log').write_text(q.stdout)
    assert 'RETURN pc=8002 end=8002 BC=0005 reads=1 fdc=0' in q.stdout
    assert 'ATA cmd=20 SC=0a CYL=0000 HEAD=a1' in q.stdout
    assert (d/'reference-output.bin').read_bytes()==pattern[256*i:256*(i+1)]
    print(n,'PASS')
assert sha(p)==h
