"""Reproduce the two autonomous Z80 copies on NEW image clones. No real devices."""
from pathlib import Path
import subprocess,os,hashlib,re,json
r=Path(__file__).resolve().parent
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
original=r/'../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN';rom=r/'experimental.rom';base=r/'../stage11/boot.hdi';source=r/'source.trd'
assert sha(original)=='96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97'
assert sha(r/'../stage11/target.rom')=='5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93'
assert sha(base)=='826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137'
assert sha(source)=='8063fea5405be4c8dcdd3bcc0c0bacc3d2158f357e6a4350ddb621f503ef4a2c'
src=source.read_bytes()
d=r/'reproduced';d.mkdir(exist_ok=True)
results={};before=base
for name,slot,lba in [('disk01',0,33283),('disk02',1,34564)]:
 out=d/(name+'.hdi');assert not out.exists(),f'New destination required: {out}'
 subprocess.run(['cp','--sparse=always',str(before),str(out)],check=True)
 env=dict(os.environ,LAB14_WRITE='YES',BOUND_LO=str(lba))
 for key in ('FAIL_WRITE','FAIL_READBACK','FDD_LIMIT','FDD_FAULT'):env.pop(key,None)
 p=subprocess.run([str(r/'copy-run'),str(original),str(rom),str(out),str(source),str(r/'probe.bin'),'2',str(slot),'1280'],env=env,cwd=r,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=240)
 (d/(name+'.log')).write_bytes(p.stdout);assert p.returncode==0
 log=p.stdout.decode();assert 'status=a5 progress=160' in log and 'VERIFIED_SECTORS=1280' in log
 assert 'ATA READ=1286 IDENTIFY=1 WRITE=1280' in log and 'read=2560 write=0' in log
 assert 'DIRECT_CALLS=160' in log and 'DATA_BYTES=655360 FORCE=0 FDD_REASON=00' in log and 'SYSTEM_RAM_DIFF=0' in log and 'BIOS_CALLS=0 HOST_WATCHDOG=0' in log
 assert [int(x) for x in re.findall(r'WRITE LBA=(\d+)',log)]==list(range(lba,lba+1280))
 lo=(lba+1)*512;hi=lo+len(src)
 with before.open('rb') as f,out.open('rb') as g:
  while f.tell()<lo:
   n=min(lo-f.tell(),1024*1024);assert f.read(n)==g.read(n)
  f.seek(hi);data=g.read(len(src));assert data==src;(d/(name+'-result.trd')).write_bytes(data)
  while True:
   a=f.read(1024*1024);b=g.read(1024*1024);assert a==b
   if not a:break
 results[name]={'before':sha(before),'after':sha(out),'payload':sha(d/(name+'-result.trd')),'verified_sectors':1280,'range':[lba,lba+1280]}
 print(name,results[name],flush=True);before=out
assert sha(base)=='826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137'
assert sha(source)=='8063fea5405be4c8dcdd3bcc0c0bacc3d2158f357e6a4350ddb621f503ef4a2c'
(d/'results.json').write_text(json.dumps(results,indent=2))
