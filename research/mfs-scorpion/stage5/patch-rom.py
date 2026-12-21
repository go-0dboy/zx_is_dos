from pathlib import Path
import sys,hashlib
source=Path(sys.argv[1])
out=Path(sys.argv[2])
assert source.resolve()!=out.resolve() and not out.exists()
data=bytearray(source.read_bytes())
assert hashlib.sha256(data).hexdigest()=='96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97'
base=16384
assert data[base+0x1e6d:base+0x1e70]==bytes.fromhex('c3b234')
assert data[base+0x3d30]==0xc9
# ROM-only dispatch before leaving DOSEN: A/B go to RAM, C/D remain original.
stub=bytes.fromhex('3af65cfe02d2b234c30087')
addr=base+0x3cad
assert data[addr:addr+len(stub)]==b'\xff'*len(stub)
data[base+0x1e6d:base+0x1e70]=bytes.fromhex('c3ad3c')
data[addr:addr+len(stub)]=stub
out.write_bytes(data)
print('patched copy',hashlib.sha256(data).hexdigest())
