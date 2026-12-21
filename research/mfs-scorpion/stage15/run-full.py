"""Reproduce the two autonomous reverse copies, on fresh TRD clones only."""
from pathlib import Path
import subprocess,os,hashlib,re,json
r=Path(__file__).resolve().parent
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
original=r/'../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN';rom=r/'experimental.rom'
blank=r/'blank.trd';expected=r/'../stage14/source.trd'
assert sha(original)=='96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97'
assert sha(blank)=='27525988ce1e5996c113c52eae127b806bedf0ec3c08d8a605c48889298d3a50'
assert sha(expected)=='8063fea5405be4c8dcdd3bcc0c0bacc3d2158f357e6a4350ddb621f503ef4a2c'
d=r/'reproduced';d.mkdir(exist_ok=True)
results={}
for name,slot,lba,source_hash in [('disk01',0,33283,'5edeb8a32e8d6c8e91ac723346730b46d0aed8050b8272725ecb755bfb179471'),('disk02',1,34564,'beded5a7844d16afce418a45f440f2eef36a60c6a4711e2028a3c91fbb132e7e')]:
 hdi=r/'../stage14/reproduced'/f'{name}.hdi';assert sha(hdi)==source_hash
 dest=d/f'{name}-restored.trd'
 assert not dest.exists(),f'New destination required: {dest}'
 dest.write_bytes(blank.read_bytes())
 env=dict(os.environ,LAB15_FDD_WRITE='YES',BOUND_LO=str(lba))
 for key in ('FDD_FAULT','FDD_PROTECT','FAIL_WRITE','FAIL_READBACK','FDD_LIMIT'):env.pop(key,None)
 p=subprocess.run([str(r/'copy-run'),str(original),str(rom),str(hdi),str(dest),str(r/'probe.bin'),'2',str(slot),'1'],env=env,cwd=r,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=300)
 (d/f'{name}.log').write_bytes(p.stdout);assert p.returncode==0
 s=p.stdout.decode()
 assert 'status=a5 progress=160' in s and 'VERIFIED_SECTORS=1280' in s and 'DIRECT_CALLS=480' in s
 assert 'ATA READ=1286 IDENTIFY=1 WRITE=0' in s and 'read=5120 write=2560' in s and 'SAVED CLONED TRD' in s
 assert 'SYSTEM_RAM_DIFF=0' in s and 'BIOS_CALLS=0 HOST_WATCHDOG=0' in s
 assert [int(x) for x in re.findall(r'READ DATA LBA=(\d+)',s)]==list(range(lba,lba+1280))
 assert sha(hdi)==source_hash and dest.read_bytes()==expected.read_bytes()
 results[name]=dict(source_sha=source_hash,restored_sha=sha(dest),range=[lba,lba+1280])
 print(name,results[name],flush=True)
(d/'results.json').write_text(json.dumps(results,indent=2))
