"""Synthetic patterned HDI. Never accepts a physical device."""
import struct,sys
from pathlib import Path
p=Path(sys.argv[1]);assert p.suffix.lower()=='.hdi' and not p.exists()
n=130*16*32
with p.open('xb') as f:
 f.write(struct.pack('<8I',0,0,4096,n*512,512,32,16,130).ljust(4096,b'\0'))
 for lba in range(n):
  f.write(struct.pack('<I',lba)+bytes((lba*13+(i%32)*37)&255 for i in range(480))+bytes(range(28)))
