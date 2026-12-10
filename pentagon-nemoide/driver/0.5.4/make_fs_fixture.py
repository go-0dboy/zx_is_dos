"""Copy an existing iS-DOS volume into a synthetic HDI; not an installer."""
import struct,sys
from pathlib import Path
b=Path(sys.argv[1]).read_bytes();assert b[:8]==b'EXTENDED' and b[0x30:0x32]==bytes([83,2]);r=b''.join(b[i+256:i+5376] for i in range(256,len(b),5376));size=int.from_bytes(r[18:20],'little');assert r[13:16]==b'DSK' and size==3200
vol=r[:size*256];d=vol[0x4a0:0x4c0];assert d[:12]==b'readme  txtA';start=int.from_bytes(d[17:19],'little');length=int.from_bytes(d[14:17],'little');assert start==1359 and length==823;assert (-sum(vol[start*256:start*256+length])&65535)==int.from_bytes(d[26:28],'little')
p=Path(sys.argv[2]);assert p.suffix.lower()=='.hdi' and not p.exists();n=130*16*32
with p.open('xb') as f:
 f.write(struct.pack('<8I',0,0,4096,n*512,512,32,16,130).ljust(4096,b'\0'));f.truncate(4096+n*512)
 for cyl in (0,64):f.seek(4096+cyl*16*32*512);f.write(vol)
