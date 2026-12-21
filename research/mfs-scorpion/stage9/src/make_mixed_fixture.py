from pathlib import Path
import struct
# Test-only MBR resize. Never apply to a real disk or an arbitrary HDI.
ref=Path('formatted.hdi').read_bytes(); assert len(ref)==256901632
v=bytearray(ref)
f=Path('fat-slave.hdi').read_bytes();assert len(f)==134218240
start=65536;n=262112
def chs(lba):
 c,r=divmod(lba,512);h,s=divmod(r,32);s+=1;assert c<1024
 return bytes([h,s|((c>>2)&0xc0),c&255])
m=512+446
assert v[m+4]==0x53 and struct.unpack_from('<I',v,m+8)[0]==32
assert not any(v[m+16:m+32])
v[m+5:m+8]=chs(start-1);struct.pack_into('<I',v,m+12,start-32)
v[m+16:m+32]=struct.pack('<B3sB3sII',0,chs(start),0x0b,chs(start+n-1),start,n)
p=512+start*512; q=512+32*512
v[p:p+n*512]=f[q:q+n*512]
for l in (0,6):struct.pack_into('<I',v,p+l*512+28,start)
assert v[512+1024*512:512+33280*512]==ref[512+1024*512:512+33280*512]
# preserve sparsity
with Path('mixed.hdi').open('xb') as o:
 for k in range(0,len(v),1048576):
  b=v[k:k+1048576]
  if any(b):o.write(b)
  else:o.seek(len(b),1)
 o.truncate(len(v))
