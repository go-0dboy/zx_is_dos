"""Synthetic, disposable drive images; no write to any connected device."""
from pathlib import Path
import struct
r=Path(__file__).resolve().parent
d=r/'fixtures';d.mkdir()
cases={'32':(980,16,32,None),'63':(980,16,63,None),'dirty-2':(980,16,32,2),'dirty-58':(980,16,32,58),'dirty-root':(980,16,32,32),'dirty-root2':(980,16,32,33),'dirty-later':(980,16,32,12345),'unsupported':(980,16,17,None),'tiny':(2,16,32,None)}
for k,(c,h,s,lba) in cases.items():
 cap=c*h*s
 with (d/f'plan-{k}.hdi').open('xb') as f:
  f.write(struct.pack('<8I',0,0,512,cap*512,512,s,h,c));f.truncate(512+cap*512)
  if lba is not None:f.seek(512+lba*512);f.write(b'PRESERVE ME')
