from pathlib import Path
import hashlib, struct
# Self-contained standard 80-track double-sided TRD: one 7-sector code file.
v=bytearray(655360)
v[:16]=b'LAB09DAT'+b'C'+struct.pack('<HHBBB',0x8000,7*256,7,0,1)
v[0x8e1:0x8e8]=bytes([7,1,0x16,1,0xe9,9,0x10])
v[0x8f5:0x8fd]=b'MFS LAB9'
for s in range(16,2560):
 v[s*256:(s+1)*256]=hashlib.shake_256(b'Lab09/TRD'+struct.pack('<H',s)).digest(256)
Path('source.trd').write_bytes(v)
print(hashlib.sha256(v).hexdigest())
