"""Experimental placement only; does not connect Lab18 executable to menu."""
from pathlib import Path
import hashlib
p=Path('extended.rom');rom=bytearray(p.read_bytes());m=Path('../stage18/manager.bin').read_bytes()
assert hashlib.sha256(rom).hexdigest()=='b47a98d55563f29ccbb94ffd529ba5ca3bfa0644d64023951fc178d784314272'
assert len(m)==3517 and hashlib.sha256(m).hexdigest()=='0a5258cbaaae5c668468fc73a46950c08908817ba156838cfe45a1ed471f2774'
start=2*16384+0x600;end=2*16384+0x1700
data=m+bytes((i*29+5)&255 for i in range(end-start-len(m)))
rom[start:end]=data
with open('experimental-storage.rom','xb') as f:f.write(rom)
print('region',hex(start),hex(end),'bytes',len(data),'stored module',len(m),'test bytes',len(data)-len(m),'sha256',hashlib.sha256(rom).hexdigest())
