"""Experimental, exact revision only: no in-place modification."""
from pathlib import Path
import struct,hashlib,sys,json
src,dst=map(Path,sys.argv[1:]); raw=src.read_bytes()
assert len(raw)==65536 and hashlib.sha256(raw).hexdigest()=='5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93'
assert not dst.exists()
rom=bytearray(raw)
def w(n): return struct.pack('<H',n)
def put(bank, a, b, expected=None):
 i=bank*16384+a
 assert expected is None or rom[i:i+len(b)]==expected
 rom[i:i+len(b)]=b
def ff(bank,a,b): put(bank,a,b,b'\xff'*len(b))
payload=Path(__file__).with_name('probe.bin').read_bytes()
# Entry copies a 10-byte paging trampoline to fixed RAM and executes it.
tramp=bytes.fromhex('01fd7f3e10ed79c3883d')
entry=bytes.fromhex('f3')+b'\x21'+w(0x2885+13)+b'\x11'+w(0x8000)+b'\x01'+w(len(tramp))+b'\xed\xb0\xc3'+w(0x8000)
# DI + three register loads + LDIR + JP = 15 bytes.
assert len(entry)==15
entry=entry[:2]+w(0x2885+len(entry))+entry[4:]
put(2,0x2885,entry+tramp,raw[0x8000+0x2885:0x8000+0x2885+len(entry+tramp)])
label=b'HDD MFS   '; put(2,0x2778,label[:-1]+bytes([label[-1]|128]),b'Calculato\xf2')
# DOS is enabled by M1 fetch at 3D88 after selecting ROM48. No host loads payload.
ff(1,0x3d88,b'\xc3'+w(0x0af7))
# Split uncompressed image across two observed all-FF regions.
first=750
loader=b'\x21'+w(0x0af7+23)+b'\x11'+w(0x8000)+b'\x01'+w(first)+b'\xed\xb0'+b'\x21'+w(0x38b9)+b'\x01'+w(len(payload)-first)+b'\xed\xb0\xc3'+w(0x8000)
assert len(loader)==22
loader=loader[:1]+w(0x0af7+len(loader))+loader[3:]
assert len(loader)+first<=777 and 0<len(payload)-first<=887
ff(1,0x0af7,loader+payload[:first]);ff(1,0x38b9,payload[first:])
dst.write_bytes(rom)
print(json.dumps(dict(payload=len(payload),first=first,second=len(payload)-first,patched_sha256=hashlib.sha256(rom).hexdigest(),modified_bytes=sum(a!=b for a,b in zip(raw,rom))),indent=2))
