from pathlib import Path
r=Path(__file__).resolve().parent
s=(r.parent/'stage36/build-image.py').read_text()
s=s.replace('MFS-Pentagon-Lab-36-diag.trd','MFS-Pentagon-Lab-43-manage.trd')
s=s.replace("s=(lab/'build-image.py')",'''chunks=[(a,b,n) for a,b,n in chunks if n not in ('scanner','scanner common')]
chunks=[(a,b.replace(bytes.fromhex('cd0848'),b'\\x00'*3) if n=='font decode then scanner/browser' else b,n) for a,b,n in chunks]
for a,n,fn in [(0x9800,'initializer','init-overlay.bin'),(0xa000,'creator','creator-overlay.bin'),(0xa800,'create-ui','create-ui.bin')]:
    chunks.append((a,(r/fn).read_bytes(),n))
s=(lab/'build-image.py')''')
exec(compile(s,str(r.parent/'stage36/build-image.py'),'exec'))
