from pathlib import Path
import subprocess,struct,hashlib
r=Path(__file__).resolve().parent
d=r/'fixtures';d.mkdir(exist_ok=True);base=r/'../stage11/boot.hdi'
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert sha(base)=='826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137'
# These mutations are test-only copies; no valid HDI is ever modified.
for name,offset,data in [('bad-mbr',1022,b'\x00\x00'),('bad-moa',1544,b'\x01'),('overlap',(32+1)*512+2*16+1,struct.pack('<I',1024))]:
 p=d/(name+'.hdi');assert not p.exists()
 subprocess.run(['cp','--sparse=always',str(base),str(p)],check=True)
 with p.open('r+b') as f:f.seek(offset);old=f.read(len(data));assert old!=data;f.seek(offset);f.write(data)
 print(name,'offset',offset,'before',old.hex(),'after',data.hex(),'sha256',sha(p))
fat=d/'fat32';fat.mkdir(exist_ok=True)
p=fat/'fat-slave.hdi'
if not p.exists():
 (fat/'source.trd').write_bytes((r/'../stage13/source.trd').read_bytes())
 subprocess.run(['python3',str(r/'../stage9/src/make_fat_fixture.py')],cwd=fat,check=True)
assert sha(p)=='d3129cc6ece1f2a475650dd0e50bf8537ce67f4bc50d267c0de62d137e2baf37'
