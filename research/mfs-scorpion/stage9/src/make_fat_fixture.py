from pathlib import Path
import struct
# 128 MiB HDI, 512/16/32, MBR FAT32 LBA type 0C.
p=Path('fat-slave.hdi')
sp=32; total=512*16*32; length=total-sp; reserved=32; fats=2; fatsz=2048; data=sp+reserved+fats*fatsz
clusters=length-reserved-fats*fatsz
assert clusters>=65525 and fatsz*128>=clusters+2
m=bytearray(512); m[446:462]=struct.pack('<B3sB3sII',0,b'\0\x01\0',0x0c,b'\xfe\xff\xff',sp,length);m[510:]=b'\x55\xaa'
b=bytearray(512);b[:3]=b'\xeb\x58\x90';b[3:11]=b'MSDOS5.0'
struct.pack_into('<HBHBHHBHHHII',b,11,512,1,reserved,fats,0,0,0xf8,0,32,16,sp,length)
struct.pack_into('<IHHIHH',b,36,fatsz,0,0,2,1,6)
b[64]=0x80;b[66]=0x29;struct.pack_into('<I',b,67,0x4c414239);b[71:82]=b'LAB09 FAT  ';b[82:90]=b'FAT32   ';b[510:]=b'\x55\xaa'
fs=bytearray(512);struct.pack_into('<I',fs,0,0x41615252);struct.pack_into('<III',fs,484,0x61417272,clusters-1281,1283);struct.pack_into('<I',fs,508,0xaa550000)
fat=bytearray(fatsz*512);struct.pack_into('<III',fat,0,0x0ffffff8,0x0fffffff,0x0fffffff)
for i in range(3,1283):struct.pack_into('<I',fat,i*4,i+1 if i<1282 else 0x0fffffff)
r=bytearray(512);r[:11]=b'SOURCE  TRD';r[11]=0x20;struct.pack_into('<H',r,26,3);struct.pack_into('<I',r,28,655360)
v=Path('source.trd').read_bytes();assert len(v)==655360
with p.open('xb') as f:
 f.write(struct.pack('<8I',0,0,512,total*512,512,32,16,512)); f.truncate(512+total*512)
 def wr(lba,x):f.seek(512+lba*512);f.write(x)
 wr(0,m);wr(sp,b);wr(sp+1,fs);wr(sp+6,b);wr(sp+7,fs);wr(sp+reserved,fat);wr(sp+reserved+fatsz,fat);wr(data,r);wr(data+1,v)
print('FAT32 data LBA',data,'clusters',clusters)
