from pathlib import Path
import hashlib
b=bytearray(655360)
b[0x8e1:0x8e8]=bytes([0,1,0x16,0,0xf0,9,0x10])
b[0x8f5:0x8fd]=b'LAB15DST'
p=Path('blank.trd')
if p.exists():assert p.read_bytes()==b
else:p.write_bytes(b)
assert hashlib.sha256(b).hexdigest()=='27525988ce1e5996c113c52eae127b806bedf0ec3c08d8a605c48889298d3a50'
