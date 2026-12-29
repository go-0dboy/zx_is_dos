"""Decode the serial printer trace and compare payload and per-frame timing.
Full trace includes asynchronous interrupt/ROM-paging events, which may differ."""
from pathlib import Path
import struct,hashlib,sys

def read(path):
    events=list(struct.iter_unpack('<4I',Path(path).read_bytes()))
    serial=[(int(v==0xfe),t) for ty,p,v,t in events if ty==1 and p==0xbffd and v in (0xf6,0xfe)]
    assert len(serial)==34102*11
    data=bytearray();timing=[]
    for i in range(0,len(serial),11):
        frame=serial[i:i+11]
        assert [frame[j][0] for j in (0,9,10)]==[0,1,1]
        data.append(sum(frame[k+1][0]<<k for k in range(8)))
        timing.extend((frame[k][1]-frame[0][1])&0xffffffff for k in range(1,11))
    for i in range(44):
        row=data[i*775:(i+1)*775]
        assert row[:6]==b'\x1b1\x1bL\x00\x03' and row[-1]==10
        assert all(row[j]==row[j+1]==row[j+2] for j in range(6,774,3))
    assert data[-2:]==b'\x1b2'
    return bytes(data),timing,len(events)

a,b=map(read,sys.argv[1:]);assert a[0]==b[0] and a[1]==b[1]
print('PASS 44 printer rows, 34102 bytes, 375122 serial bits; exact start/data/stop framing')
print('PASS 341020 within-frame relative T-state intervals identical')
print('Payload SHA256',hashlib.sha256(a[0]).hexdigest())
print('Full event counts base',a[2],'candidate',b[2],'; full absolute timing not identical')
