from pathlib import Path
from PIL import Image
import sys
p=Path(sys.argv[1]);out=Path(sys.argv[2]);buf=p.read_bytes();assert len(buf)==6912
# Native ZX screen: interleaved 6144 bitmap bytes + 768 attribute bytes.
# Non-flash phase, standard RGB palette, 3x integer pixels.
rgb=bytearray(256*192*3)
for y in range(192):
 for x in range(256):
  a=buf[6144+(y//8)*32+x//8]
  b=buf[((y&192)<<5)|((y&7)<<8)|((y&56)<<2)|(x//8)]
  c=(a&7) if b&(128>>(x&7)) else ((a>>3)&7)
  v=255 if a&64 else 205
  i=3*(y*256+x);rgb[i:i+3]=bytes((v if c&2 else 0,v if c&4 else 0,v if c&1 else 0))
im=Image.frombytes('RGB',(256,192),bytes(rgb))
im.resize((768,576),Image.Resampling.NEAREST).save(out)
