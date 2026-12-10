from pathlib import Path
import struct,sys
src=Path(sys.argv[1]);dst=Path(sys.argv[2]);patched=int(sys.argv[3]);r=bytearray(src.read_bytes());r=r[:3200*256];r.extend(bytes((4096-3200)*256));r[18:20]=(4096).to_bytes(2,"little");r[256+400:768]=bytes(112)
def used(i):return bool(r[256+i//8]&(128>>(i%8)))
def alloc(p):
 n=(len(p)+255)//256;s=next(i for i in range(3,4096-n+1) if all(not used(j) for j in range(i,i+n)))
 for i in range(s,s+n):r[256+i//8]|=128>>(i%8)
 r[s*256:(s+n)*256]=p.ljust(n*256,b'\0');return s
def payload(d):
 s=int.from_bytes(d[17:19],'little');n=int.from_bytes(d[14:17],'little');return bytes(r[s*256:s*256+n])
def add(pos,name,orig,p):
 d=bytearray(orig);d[:11]=name;d[14:17]=len(p).to_bytes(3,'little');d[17:19]=alloc(p).to_bytes(2,'little');d[19:26]=b'\0'*7;d[26:28]=(-sum(p)&65535).to_bytes(2,'little');r[pos:pos+32]=d;print(name,d.hex())
# Replace four optional Chic/ROM entries in laboratory BOOT directory only.
d=r[0x2de0:0x2e00];add(0x2860,b'uni_con com',d,payload(d))
d=r[0x2e40:0x2e60];p=bytearray(payload(d));assert len(p)==628 and p[0x15:0x17]==b'\xed\x79';
if patched:p[0x15:0x17]=b'\0\0'
add(0x2880,b'uni_bootsys',d,p)
d=r[0x2a80:0x2aa0];add(0x28a0,b'is_dos  sys',d,payload(d))
d=r[0x2a80:0x2aa0];d[12:14]=b'\0\0';add(0x28c0,b'is_dos  rom',d,b'\0')
# no pre-existing KAY signature
assert r[125:128]!=b'KAY'
n=980*16*32
with dst.open('wb') as f:
 f.write(struct.pack('<8I',0,0,4096,n*512,512,32,16,980).ljust(4096,b'\0'));f.truncate(4096+n*512);f.seek(4096+64*16*32*512);f.write(r)
