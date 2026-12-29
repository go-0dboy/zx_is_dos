"""Classify every two-byte reference to retired RLE decoder in all native resources.
No proof for arbitrary computed pointers; guest runtime guard covers exercised paths."""
from pathlib import Path
import sys,json,hashlib
r=Path(__file__).resolve().parent
sys.path.insert(0,str(r/'manager'))
from zxpack import unpack
m=r/'manager';d=json.loads((m/'image.json').read_text());t=(m/'MFS-Pentagon-Lab-66.trd').read_bytes()
assert hashlib.sha256(t).hexdigest()==d['sha256']=='088bda1669ae161a21e0fb5059299fd5420d38d5f87dd59c99165ae56e07c074'
refs=[];absolute=[];lo=bytearray(16384)
ops={0xcd,0xc3,0xcc,0xc4,0xd4,0xdc,0xe4,0xec,0xf4,0xfc,0xc2,0xca,0xd2,0xda,0xe2,0xea,0xf2,0xfa}
for s in d['segments']:
    assert s['packed'] in (0,2)
    a=s['address'];x=t[4096+s['offset']:4096+s['offset']+s['stored_length']]
    raw=unpack(x,s['length']) if s['packed']==2 else x
    assert hashlib.sha256(raw).hexdigest()==s['sha256']
    if 0x8000<=a<0xc000:lo[a-0x8000:a-0x8000+len(raw)]=raw
    if a==0xc600:
        assert len(raw)==45
        continue
    for i in range(len(raw)-1):
        v=raw[i]+256*raw[i+1]
        if 0xc600<=v<0xc62d:
            refs.append((a+i,v))
            if i and raw[i-1] in ops:absolute.append((a+i-1,v))
assert not absolute,absolute
assert refs==[(0x8ebd,0xc611),(0x8f96,0xc60f),(0x8f9c,0xc602),(0x8fcb,0xc618),(0x98da,0xc622),(0xac28,0xc621)],refs
for a,b,why in [(0x8ebd,'11c6ac','LD DE,#ACC6'),(0x8f95,'e60fc630','AND #0F; ADD A,#30'),(0x8f9b,'3802c607','JR C,+2; ADD A,#07'),(0x8fca,'e618c640','AND #18; ADD A,#40'),(0x98da,'22c689','LD (#89C6),HL'),(0xac28,'21c6ac','LD HL,#ACC6')]:
    raw=bytes.fromhex(b);assert lo[a-0x8000:a-0x8000+len(raw)]==raw
    print(f'#{a:04X}: {why}, not an address of the retired routine')
print('No absolute JP/CALL byte candidates in the 18 retained resources. All six address-like pairs classified.')
print('TRD stores no mode-1/RLE chunks; unchanged TRD includes the old decoder for legacy compatibility.')
print('This is not a proof of computed control transfers; runtime read/write guard required.')
