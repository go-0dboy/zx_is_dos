"""Experimental seeded iS-DOS volume and installation DSK, adapted from project 0.6.0.
Never writes input or hardware. Creates a 4096-block volume inside Lab07 SYSTEM.
"""
from pathlib import Path
import struct,hashlib,shutil
src=Path('installer.DSK');dst=Path('tune-bounds-v2.DSK');hdi=Path('boot-bounds-v2.hdi')
b=bytearray(src.read_bytes());assert hashlib.sha256(b).hexdigest()=='69f1f92268c67cec770e67de9609e293198913f64d8a184c67f6e0448b261f16'
assert b[:8]==b'EXTENDED' and b[0x30:0x32]==bytes([83,2])
r=bytearray(b''.join(b[i+256:i+5376] for i in range(256,len(b),5376)))
def used(i):return bool(r[256+i//8]&(128>>(i%8)))
def mark(i,v):
 q=256+i//8;m=128>>(i%8);r[q]=(r[q]|m) if v else (r[q]&~m)
def alloc(payload,size):
 n=(len(payload)+255)//256
 s=next(i for i in range(3,size-n+1) if all(not used(j) for j in range(i,i+n)))
 for i in range(s,s+n):mark(i,True)
 r[s*256:(s+n)*256]=payload.ljust(n*256,b'\0');return s
def payload(d):
 s=int.from_bytes(d[17:19],'little');n=int.from_bytes(d[14:17],'little');return bytes(r[s*256:s*256+n])
def setdesc(d,p,s):
 d[14:17]=len(p).to_bytes(3,'little');d[17:19]=s.to_bytes(2,'little');d[26:28]=(-sum(p)&65535).to_bytes(2,'little');return d
# Reallocate the larger guarded driver in a previously free run.
pos=0x2da0;d=r[pos:pos+32];assert d[:12]==b'ide+6   blkA'
old=payload(d);assert hashlib.sha256(old).hexdigest()=='2102a2d293fd7b1359f1e36f7a2143ec1bd8d0567026852f4ca8d8e0bee6147c'
p=Path('ide+6-profile.blk').read_bytes();assert hashlib.sha256(p).hexdigest()=='057047c76677e7ef30a4474d495db46346537b98f71cda4438bc9f5323e63204'
s=alloc(p,3200);ostart=int.from_bytes(d[17:19],'little')
for i in range(ostart,ostart+(len(old)+255)//256):assert used(i);mark(i,False)
r[pos:pos+32]=setdesc(d,p,s)
# IDE_TUNE as in Lab0.6.0, now C=2. B disabled by guard.
pos=0x500;d=r[pos:pos+32];q=payload(d);assert q.endswith(b'\x03')
q=q[:-1]+b'A:BOOT\\IDE\\ide_tune /m ide+6.blk\rA:BOOT\\IDE\\ide_tune /C:2\r\x03';assert len(q)<256
s=int.from_bytes(d[17:19],'little');r[s*256:(s+1)*256]=q.ljust(256,b'\0');r[pos:pos+32]=setdesc(d,q,s)
for j,i in enumerate(range(256,len(b),5376)):b[i+256:i+5376]=r[j*5120:(j+1)*5120]
with dst.open('xb') as f:f.write(b)
# Existing 0.6.0 fixture approach: seed volume (NOT create.com).
r=r[:3200*256];r.extend(bytes((4096-3200)*256));r[18:20]=(4096).to_bytes(2,'little');r[256+400:768]=bytes(112)
def add(pos,name,orig,p):
 d=bytearray(orig);d[:11]=name;d[19:26]=b'\0'*7;r[pos:pos+32]=setdesc(d,p,alloc(p,4096))
d=r[0x2de0:0x2e00];add(0x2860,b'uni_con com',d,payload(d))
d=r[0x2e40:0x2e60];p=payload(d);assert len(p)==628 and p[0x15:0x17]==b'\0\0'
add(0x2880,b'uni_bootsys',d,p)
d=r[0x2a80:0x2aa0];add(0x28a0,b'is_dos  sys',d,payload(d))
d=r[0x2a80:0x2aa0];d[12:14]=b'\0\0';add(0x28c0,b'is_dos  rom',d,b'\0')
assert r[125:128]!=b'KAY'
ref=Path('../stage7/trace.hdi');assert not hdi.exists()
# Sparse copy of ordinary image; then write only SYSTEM.
with ref.open('rb') as i,hdi.open('xb') as o:
 while chunk:=i.read(1024*1024): 
  if any(chunk):o.write(chunk)
  else:o.seek(len(chunk),1)
 o.truncate(ref.stat().st_size);o.seek(512+1024*512);o.write(r)
Path('seed-v2.raw').write_bytes(r)
print('seeded blocks',len(r)//256,'volume start LBA1024; guarded driver allocated in DSK')
