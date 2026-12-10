"""Build delivery ROM and disk from original Flash, patched 64 KiB ROM and 0.5.4 DSK."""
from pathlib import Path
import sys
flash,rom,dsk,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
f=flash.read_bytes();p=rom.read_bytes();assert len(f)==524288 and len(p)==65536;assert p[:16384]==f[0x20000:0x24000] and p[0xc000:]==f[0x2c000:0x30000]
(out/'Pentagon1024zp_CE_KAYBOOT-slot2-test.BIN').write_bytes(f[:0x20000]+p+f[0x30000:])
b=bytearray(dsk.read_bytes());r=bytearray(b''.join(b[i+256:i+5376] for i in range(256,len(b),5376)));d=r[0x2e40:0x2e60];assert d[:12]==b'uni_ClassysA';s=int.from_bytes(d[17:19],'little');assert int.from_bytes(d[14:17],'little')==628;u=r[s*256:s*256+628];assert u[0x15:0x17]==b'\xed\x79';u[0x15:0x17]=b'\0\0';r[s*256:s*256+628]=u;r[0x2e40+26:0x2e40+28]=(-sum(u)&65535).to_bytes(2,'little')
for j,i in enumerate(range(256,len(b),5376)):b[i+256:i+5376]=r[j*5120:(j+1)*5120]
(out/'ISDOS_IDE6_KAYBOOT.DSK').write_bytes(b);(out/'uni_Clas.sys').write_bytes(u)
