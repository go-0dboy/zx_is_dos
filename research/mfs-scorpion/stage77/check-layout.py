"""Compare previous layout to Lab77, including base FDD patches."""
from pathlib import Path
import json,sys
oldrom,oldlayout,newrom,newlayout=map(Path,sys.argv[1:])
def addresses(layout,fdd_end):
    result=set(range(0x483f,fdd_end))|set(range(0x7d88,0x7d8e))|set(range(0xa12b,0xa133))
    for p in json.loads(layout.read_text())['patches']:
        result.update(range(p['offset'],p['offset']+p['length']))
    return result
old=addresses(oldlayout,0x497d);new=addresses(newlayout,0x497d)
allowed=set(range(0x4000+0x0b1e,0x4000+0x0b20)) | set(range(0x4000+0x1f00,0x4000+0x1f15)) | set(range(0x4000+0x0af7,0x4000+0x0b1e)) | set(range(0x4000+0x097d,0x4000+0x0a00))
assert new<=old|allowed
a=oldrom.read_bytes();b=newrom.read_bytes();assert len(a)==len(b)==524288
diff={i for i,(x,y) in enumerate(zip(a,b)) if x!=y}
assert diff<=old|allowed and a[:0x4000]==b[:0x4000] and a[0xc000:]==b[0xc000:]
print('New write addresses restricted to previously reserved ROM1 FF windows:',len(new-old))
print('ROM0 and ROM3–31 identical; actual changed bytes:',len(diff))
m=json.loads(newlayout.read_text());print('Payload capacity',m['payload_capacity'],'payload',m['payload_bytes'],'reserve',m['payload_capacity']-m['payload_bytes'])
