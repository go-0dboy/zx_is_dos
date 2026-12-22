"""Optional one-time extraction of legacy assets from the pinned user image."""
from pathlib import Path
import sys,hashlib,json
def sha(x):return hashlib.sha256(x).hexdigest()
base=Path(sys.argv[1]).read_bytes()
assert sha(base)=='53d92faf4cae7221b3bbeb0975dedeb539081f56c55f93655553e156ce5bf346'
def w(n):return struct.pack('<H',n)
boot=base[4096:4096+8238];p=16;chunks=[]
assert boot[5:p]==bytes.fromhex('f301fd7f3e16ed7931f0bf')
while boot[p:p+3]!=bytes.fromhex('c300d6'):
 assert boot[p:p+4]==bytes.fromhex('2a535c11')
 off=int.from_bytes(boot[p+4:p+6],'little');assert boot[p+6:p+8]==bytes.fromhex('1911')
 addr=int.from_bytes(boot[p+8:p+10],'little');p+=10
 if boot[p:p+3]==bytes.fromhex('cd00c6'):
  p+=3;q=off;raw=bytearray()
  while t:=boot[q]:
   q+=1
   if t<128:raw.extend(boot[q:q+t]);q+=t
   else:
    d=((t&7)<<8)|boot[q];q+=1
    assert 0<d<=len(raw)
    for _ in range(((t>>3)&15)+3):raw.append(raw[-d])
  q+=1;packed=True
 else:
  assert boot[p]==1 and boot[p+3:p+5]==bytes.fromhex('edb0')
  n=int.from_bytes(boot[p+1:p+3],'little');p+=5;q=off+n;raw=boot[off:q];packed=False
 chunks.append([addr,bytes(raw),boot[off:q],packed])


assets={f'{a:04x}':b.hex() for a,b,_,_ in chunks if a!=0xa000}
assets.update(basic=boot[4+int.from_bytes(boot[2:4],'little'):].hex(),module=base[49*256:49*256+3272].hex(),catalog=base[2048:2304].hex())
data=json.dumps(assets,indent=1).encode()
assert sha(data)=='3a2c30723ecfa6ebe811f2c4d2a0131b05735bc93492c9c2016a090ac78974fa'
with Path('segments.json').open('xb') as f:f.write(data)
