from pathlib import Path
import tempfile,runpy,os,subprocess,sys,hashlib
r=Path(__file__).resolve().parent
m=Path(os.environ.get('MFS_MANAGER',r/'unified-manager')).resolve()
f=runpy.run_path(str(m/'test-gap.py')); rec=f['rec']
base=Path(os.environ['LAB49_ROM512']).resolve()

disks=list(m.glob('MFS-Pentagon-Lab-*.trd'));assert len(disks)==1
disk=disks[0]
root=Path(tempfile.mkdtemp());print(root,flush=True)
patch=runpy.run_path(str(r/'build-rom.py'))['patch']
rom512=root/'candidate512.bin'; patch(base,rom512)
stock=root/'stock64.bin';stock.write_bytes(base.read_bytes()[:65536])
rom=root/'candidate64.bin';rom.write_bytes(rom512.read_bytes()[:65536])
raw=bytearray(655360);raw[2273:2281]=bytes([0,1,22,0,240,9,16,0]);raw[2293:2301]=b'TESTDISK'
blank=bytes(raw)
for i in range(16,2560):raw[i*256:i*256+256]=hashlib.shake_256(i.to_bytes(2,'little')).digest(256)
src=bytes(raw)
source=root/'initial.hdi';f['create'](source,[f['pad'],rec(1,1024,1283,'trd'),f['ref']],False)
with source.open('r+b') as out:
 out.seek(1025*512);out.write(rec(1,1026,1281,'Disk01').ljust(1020,b'\0')+b'TRT\xaa')
for mode in (sys.argv[1:] or ['copy-stock','copy-import','copy-export']):
 d=root/mode;d.mkdir();hd=d/'drive.hdi';fl=d/'media.trd'
 original=root/'copy-import/drive.hdi' if mode=='copy-export' else source
 subprocess.run(['cp','--sparse=always',original,hd],check=True)
 fl.write_bytes(src if mode=='copy-import' else blank)
 with (d/'run.log').open('w') as log:
  q=subprocess.run(['stdbuf','-oL',m/'copy-run',base,stock if mode=='copy-stock' else rom,disk,hd,mode,fl],cwd=d,env={**os.environ,'LAB38_WRITE':'YES'},stdout=log,stderr=subprocess.STDOUT,timeout=900)
 log=(d/'run.log').read_text();assert q.returncode==0,(mode,log[-600:])
 with original.open('rb') as a,hd.open('rb') as b:
  off=0
  while data:=a.read(1048576):
   expected=bytearray(data)
   if mode=='copy-import':
    lo=1028*512;start=max(lo,off);end=min(lo+len(src),off+len(data))
    if end>start:expected[start-off:end-off]=src[start-lo:end-lo]
   assert b.read(len(data))==expected,(mode,off)
   off+=len(data)
  assert not b.read(1)
 assert fl.read_bytes()==(src if mode in ('copy-import','copy-export') else blank)
 print(mode,log.splitlines()[-1],hashlib.sha256(fl.read_bytes()).hexdigest(),flush=True)
