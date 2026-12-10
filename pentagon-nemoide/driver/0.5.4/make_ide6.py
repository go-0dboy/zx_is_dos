"""Rebuild copy of original Disk03; preserve embedded boot system and utilities."""
from pathlib import Path
import sys,hashlib,struct
src,driver,dst=map(Path,sys.argv[1:]); b=bytearray(src.read_bytes());p=driver.read_bytes();assert hashlib.sha256(p).hexdigest()=='2102a2d293fd7b1359f1e36f7a2143ec1bd8d0567026852f4ca8d8e0bee6147c'
assert b[:8]==b'EXTENDED' and b[0x30:0x32]==bytes([83,2]); assert all(v==21 for v in b[0x34:0x34+166]);r=bytearray(b''.join(b[i+256:i+5376] for i in range(256,len(b),5376)));orig=bytes(r);size=int.from_bytes(r[18:20],'little');assert size==3200 and r[13:16]==b'DSK'
def used(i):return bool(r[256+i//8]&(128>>(i%8)))
def mark(i,v):
 mask=128>>(i%8);q=256+i//8;r[q]=(r[q]|mask) if v else (r[q]&~mask)
def allocate(payload):
 n=(len(payload)+255)//256;start=next(i for i in range(3,size-n+1) if all(not used(j) for j in range(i,i+n)))
 for i in range(start,start+n):mark(i,True)
 r[start*256:(start+n)*256]=payload.ljust(n*256,b'\0');return start
def setdesc(d,p,start):
 d[14:17]=len(p).to_bytes(3,'little');d[17:19]=start.to_bytes(2,'little');d[26:28]=(-sum(p)&65535).to_bytes(2,'little');return d
pos=0x2da0;d=r[pos:pos+32];assert d[:12]==b'ide+5   blkA';old=int.from_bytes(d[17:19],'little');oldsz=int.from_bytes(d[14:17],'little');assert (old,oldsz)==(1165,1120);assert hashlib.sha256(r[old*256:old*256+oldsz]).hexdigest()=='e5438158bc86c256644140e200a30a30f6a6bc152fedb527cdd1b921522e6497'
start=allocate(p)
for i in range(old,old+(oldsz+255)//256):assert used(i);mark(i,False)
d[4]=ord('6');r[pos:pos+32]=setdesc(d,p,start)
# Both file and memory tuner use the new name.
pos=0x2d20;d=r[pos:pos+32];assert d[:12]==b'fil_tunebatA';s=int.from_bytes(d[17:19],'little');l=int.from_bytes(d[14:17],'little');q=r[s*256:s*256+l];assert q.count(b'ide+5.blk')==1;q=q.replace(b'ide+5.blk',b'ide+6.blk');r[s*256:s*256+l]=q;r[pos:pos+32]=setdesc(d,q,s)
# Memory tuner targets the new actual resident name.
pos=0x2e60;d=r[pos:pos+32];assert d[:12]==b'mem_tunebatA';s=int.from_bytes(d[17:19],'little');l=int.from_bytes(d[14:17],'little');q=r[s*256:s*256+l];assert q.count(b'ide+5.blk')==1;q=q.replace(b'ide+5.blk',b'ide+6.blk');r[s*256:s*256+l]=q;r[pos:pos+32]=setdesc(d,q,s)
# Add one installer in an unused root slot, without deleting utilities or modifying boot snapshot.
assert r[0x300+21:0x300+23]==bytes([16,14]) and not any(r[0x500:0x520]);q=b'Q:RES\\set ide+5.blk /e\rQ:RES\\set A:BOOT\\IDE\\ide+6.blk\r\x03';s=allocate(q);d=bytearray(32);d[:12]=b'inst_6  batA';d[30:32]=orig[0x2da0+30:0x2da0+32];r[0x500:0x520]=setdesc(d,q,s);r[0x315:0x317]=bytes([17,15]);assert r[:256]==orig[:256]
for j,i in enumerate(range(256,len(b),5376)):b[i+256:i+5376]=r[j*5120:(j+1)*5120]
dst.write_bytes(b);print('driver block',start,'installer block',s,'changed raw sectors',sum(r[i:i+1024]!=orig[i:i+1024] for i in range(0,len(r),1024)))
