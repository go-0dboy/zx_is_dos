from pathlib import Path
import hashlib
p=Path('../stage17/installer.DSK');b=p.read_bytes()
assert hashlib.sha256(b).hexdigest()=='69f1f92268c67cec770e67de9609e293198913f64d8a184c67f6e0448b261f16'
r=b''.join(b[i+256:i+5376] for i in range(256,len(b),5376));d=r[0x2da0:0x2dc0]
assert d[:12]==b'ide+6   blkA'
start=int.from_bytes(d[17:19],'little');n=int.from_bytes(d[14:17],'little')
old=r[start*256:start*256+n]
assert hashlib.sha256(old).hexdigest()=='2102a2d293fd7b1359f1e36f7a2143ec1bd8d0567026852f4ca8d8e0bee6147c'
with open('original.blk','xb') as f:f.write(old)
