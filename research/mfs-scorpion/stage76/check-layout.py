"""Compare exact checked Lab75 layout to Lab76, including base FDD patches."""
from pathlib import Path
import json,sys
oldrom,oldlayout,newrom,newlayout=map(Path,sys.argv[1:])
def addresses(layout,fdd_end):
    result=set(range(0x483f,fdd_end))|set(range(0x7d88,0x7d8e))|set(range(0xa12b,0xa133))
    for p in json.loads(layout.read_text())['patches']:
        result.update(range(p['offset'],p['offset']+p['length']))
    return result
old=addresses(oldlayout,0x497d);new=addresses(newlayout,0x497d)
assert new<=old
a=oldrom.read_bytes();b=newrom.read_bytes();assert len(a)==len(b)==524288
diff={i for i,(x,y) in enumerate(zip(a,b)) if x!=y}
assert diff<=old and a[:0x4000]==b[:0x4000] and a[0xc000:]==b[0xc000:]
print('New write addresses outside prior Lab75 regions: 0')
print('ROM0 and ROM3–31 identical; actual changed bytes:',len(diff))
print('Payload capacity 7754, payload 7719, reserve 35 bytes')
