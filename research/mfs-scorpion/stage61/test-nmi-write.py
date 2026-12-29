"""ROM boot errors and full blank HDI creation, exact complete disk comparison."""
from pathlib import Path
import os,runpy,tempfile,subprocess,struct,sys
r=Path(__file__).resolve().parent;m=r/'manager';f=runpy.run_path(str(m/'test-gap.py'))
base=Path(os.environ['LAB49_ROM512']).resolve();rom=Path(os.environ['MFS_ROM512']).resolve()
disk=m/'MFS-Pentagon-Lab-56.trd';rec=f['rec'];header,mbr,_=f['image']([])
# Existing ProfROM observed CHS fields: start SPT, end (capacity low word -1)&fffe.
expected_mbr=bytearray(mbr);expected_mbr[448]=32;struct.pack_into('<H',expected_mbr,452,(f['cap']-1)&0xfffe)
with tempfile.TemporaryDirectory() as tmp:
 for mode in (sys.argv[1:] or ('create-zero',)):
  d=Path(tmp)/mode;d.mkdir();p=d/'drive.hdi'
  if mode!='error-no-hdd':
   with p.open('xb') as out:
    out.truncate((f['cap']+1)*512);out.seek(0);out.write(header)
    if mode=='error-no-mfs':
     sector=bytearray(mbr);sector[450]=0x0c;out.write(sector)
    elif mode=='error-bad-mbr':out.write(b'X'+bytes(511))
   before=f['sha'](p)
  q=subprocess.run([r/'nmi-ui-run',base,rom,disk,p if mode!='error-no-hdd' else 'none',mode],cwd=d,env={**os.environ,'LAB38_WRITE':'YES'},capture_output=True,text=True,timeout=180)
  assert q.returncode==0,(mode,q.stdout[-3000:],q.stderr)
  if mode=='create-zero':
   root=(f['pad']+rec(1,1024,1283,'trd')+rec(3,2307,512,'isdos')).ljust(1022,b'\0')+b'T\xaa'
   child=rec(1,1026,1281,'Disk01').ljust(1020,b'\0')+b'TRT\xaa'
   expected=d/'expected.hdi'
   with expected.open('xb') as out:
    out.truncate((f['cap']+1)*512);out.seek(0);out.write(header);out.write(expected_mbr)
    out.seek(33*512);out.write(root);out.seek(1025*512);out.write(child)
   assert f['sha'](p)==f['sha'](expected),(mode,f['sha'](p),f['sha'](expected))
  elif mode!='error-no-hdd':assert f['sha'](p)==before
  assert "NMI during ATA write seen=1" in q.stdout
  for line in q.stdout.splitlines():
   if line.startswith("NMI "):print(line,flush=True)
  print(mode,q.stdout.splitlines()[-1],flush=True)
