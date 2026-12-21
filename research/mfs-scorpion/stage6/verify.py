from pathlib import Path
import struct
root=Path(__file__).parent/'images'
b,c,a=[(root/p).read_bytes()[512:] for p in ('global-only.hdi','isdos-created.hdi','isdos.hdi')]
def changed(x,y):
    return [i for i in range(len(x)//512) if x[i*512:(i+1)*512]!=y[i*512:(i+1)*512]]
assert len(b)==len(c)==len(a)==129024*512
assert changed(b,c)==[63,64]
d=c[63*512:63*512+16]
assert d==bytes.fromhex('03 41 00 00 00 00 00 08 00 00 69 73 64 6f 73 20')
start,n=struct.unpack_from('<I',d,1)[0],struct.unpack_from('<I',d,6)[0]
assert (start,n)==(65,2048)
assert not any(c[start*512:(start+n)*512])
assert not any(a[start*512:(start+n)*512])
assert c[65*512-2:65*512]==b'\x54\xaa'
assert changed(c,a)==[0,63]
assert [(i,x,y) for i,(x,y) in enumerate(zip(c[:65*512],a[:65*512])) if x!=y]==[(446,0,128),(63*512,3,131)]
print('Verified: creation, activation, zeroed data, sector diffs.')
