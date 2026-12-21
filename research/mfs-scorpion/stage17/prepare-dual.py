"""Prepare a disposable installer DSK with Lab08's exact two-device guarded driver."""
from pathlib import Path
import hashlib
src=Path('installer.DSK');out=Path('dual.DSK')
b=bytearray(src.read_bytes());assert hashlib.sha256(b).hexdigest()=='69f1f92268c67cec770e67de9609e293198913f64d8a184c67f6e0448b261f16'
assert b[:8]==b'EXTENDED' and b[0x30:0x32]==bytes([83,2])
r=bytearray(b''.join(b[i+256:i+5376] for i in range(256,len(b),5376)))
def used(i):return bool(r[256+i//8]&(128>>(i%8)))
def mark(i,v):
 q=256+i//8;m=128>>(i%8);r[q]=(r[q]|m) if v else (r[q]&~m)
def alloc(payload):
 n=(len(payload)+255)//256
 s=next(i for i in range(3,3200-n+1) if all(not used(j) for j in range(i,i+n)))
 for i in range(s,s+n):mark(i,True)
 r[s*256:(s+n)*256]=payload.ljust(n*256,b'\0');return s
def payload(d):
 s=int.from_bytes(d[17:19],'little');n=int.from_bytes(d[14:17],'little');return bytes(r[s*256:s*256+n])
def setdesc(d,p,s):
 d[14:17]=len(p).to_bytes(3,'little');d[17:19]=s.to_bytes(2,'little');d[26:28]=(-sum(p)&65535).to_bytes(2,'little');return d
pos=0x2da0;d=r[pos:pos+32];assert d[:12]==b'ide+6   blkA'
old=payload(d);assert hashlib.sha256(old).hexdigest()=='2102a2d293fd7b1359f1e36f7a2143ec1bd8d0567026852f4ca8d8e0bee6147c'
p=Path('dual-profile.blk').read_bytes();assert hashlib.sha256(p).hexdigest()=='bdad4c837bb97474e8154b12cb868640b8100b825bc9bc576070f84dc267b900'
s=alloc(p);ostart=int.from_bytes(d[17:19],'little')
for i in range(ostart,ostart+(len(old)+255)//256):assert used(i);mark(i,False)
r[pos:pos+32]=setdesc(d,p,s)
pos=0x500;d=r[pos:pos+32];q=payload(d);assert q.endswith(b'\x03')
q=q[:-1]+b'A:BOOT\\IDE\\ide_tune /m ide+6.blk\rA:BOOT\\IDE\\ide_tune /C:2 /D:80\r\x03';assert len(q)<256
s=int.from_bytes(d[17:19],'little');r[s*256:(s+1)*256]=q.ljust(256,b'\0');r[pos:pos+32]=setdesc(d,q,s)
for j,i in enumerate(range(256,len(b),5376)):b[i+256:i+5376]=r[j*5120:(j+1)*5120]
with out.open('xb') as f:f.write(b)
print('driver bytes',len(p),'installer sha256',hashlib.sha256(b).hexdigest())
