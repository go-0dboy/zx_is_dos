"""Experimental only; add matching marker to already tested Lab15 ROM driver image."""
from pathlib import Path
import hashlib,subprocess
r=Path(__file__).resolve().parent
subprocess.run(['python3',str(r.parent/'stage15/patch-rom.py')],check=True)
raw=(r.parent/'stage15/experimental.rom').read_bytes()
b=bytearray(raw)
a=0x8000+0x212b
assert b[a:a+8]==b'\xff'*8
b[a:a+8]=b'MFS46VG9'
(r/'experimental.rom').write_bytes(b)
print('experimental ROM SHA',hashlib.sha256(b).hexdigest())
