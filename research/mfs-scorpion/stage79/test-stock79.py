"""Compare the two remaining stock menu paths against the exact original SA0."""
from pathlib import Path
import os,tempfile,subprocess,hashlib
r=Path(__file__).resolve().parent
base=Path(os.environ['LAB49_ROM512']).resolve();rom=Path(os.environ['MFS_ROM512']).resolve()
with tempfile.TemporaryDirectory() as tmp:
 d=Path(tmp);dummy=d/'kernel.bin';dummy.write_bytes(bytes(25600))
 floppy=d/'synthetic.trd';raw=bytearray(655360);raw[2273:2281]=bytes([0,1,22,0,240,9,16,0]);raw[2293:2301]=b'TESTDISK';floppy.write_bytes(raw)
 for name,keys,fl in [('trdos-cat',('dex','dex'),True),('basic48',('dddde','ddde'),False)]:
  outputs=[]
  for idx,(label,p) in enumerate([('original',base),('candidate',rom)]):
   sub=d/name/label;sub.mkdir(parents=True);target=sub/'rom64.bin';target.write_bytes(p.read_bytes()[:65536])
   env={**os.environ,'BASE_ROM':str(base),'EXPECTED_KERNEL':str(dummy),'MGR_PAYLOAD':str(r/'manager/copy.bin'),'GUARD':'1'}
   if idx:env['CHECK_REGION']='1'
   if fl:env['FLOPPY']=str(floppy)
   q=subprocess.run([r/'preserve-run',target,'15','0','none',keys[idx]],env=env,cwd=sub,capture_output=True,text=True,timeout=180)
   assert q.returncode==0,(name,label,q.stdout[-1500:],q.stderr)
   assert 'ATA_WRITES=0' in q.stdout
   final='cat.ppm' if fl else f'key{len(keys[idx]):02d}-e.ppm'
   line=next(x for x in q.stdout.splitlines() if x.startswith(final))
   print(name,label,line,flush=True)
   outputs.append((sub/final).read_bytes())
  assert outputs[0]==outputs[1],name
  print(name,'PASS identical screen, original ATA write count zero',flush=True)
 assert floppy.read_bytes()==raw
