from pathlib import Path
import sys
b=bytearray(Path(sys.argv[1]).read_bytes());r=bytearray(b''.join(b[i+256:i+5376] for i in range(256,len(b),5376)))
d=r[0x500:0x520];assert d[:12]==b'inst_6  batA';s=int.from_bytes(d[17:19],'little');l=int.from_bytes(d[14:17],'little');q=r[s*256:s*256+l];assert q.endswith(b'\x03');q=q[:-1]+b'A:BOOT\\IDE\\ide_tune /m ide+6.blk\rA:BOOT\\IDE\\ide_tune /B:0 /C:64\r\x03';assert len(q)<256
r[s*256:(s+1)*256]=q.ljust(256,b'\0');d[14:17]=len(q).to_bytes(3,'little');d[26:28]=(-sum(q)&65535).to_bytes(2,'little');r[0x500:0x520]=d
for j,i in enumerate(range(256,len(b),5376)):b[i+256:i+5376]=r[j*5120:(j+1)*5120]
Path(sys.argv[2]).write_bytes(b)
