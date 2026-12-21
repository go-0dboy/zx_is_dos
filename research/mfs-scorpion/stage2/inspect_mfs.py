#!/usr/bin/env python3
"""Read-only inspection of the three reference HDI snapshots. Not a general MFS writer."""
import argparse,struct,hashlib
from pathlib import Path
# MOA routine described by Vega in ZX-News #54 (2000), section 2.7.
# Generate the CCITT polynomial table as little-endian words, then index
# the *bytes* of the table (not the words), reproducing the published routine.
def mfs_crc(data):
    words=[]
    for n in range(256):
        w=n<<8
        for _ in range(8):
            w=((w<<1) ^ (0x1021 if w & 0x8000 else 0)) & 0xffff
        words.append(w)
    tab=struct.pack('<256H',*words)
    d=e=255
    for v in data:
        i=v^e
        e=d^tab[i]
        d=tab[i+1]
    return e|(d<<8)
p=argparse.ArgumentParser()
p.add_argument('image',type=Path)
p.add_argument('--verify',choices=('global','collection','final'))
a=p.parse_args()
with a.image.open('rb') as f:
    h=f.read(512)
    _,_,off,dsize,bps,spt,heads,cyl=struct.unpack_from('<8I',h)
    assert bps==512 and off==512 and dsize==spt*heads*cyl*bps
    assert a.image.stat().st_size==off+dsize
    def sec(lba,n=1):
        assert 0<=lba and lba+n<=dsize//512
        f.seek(off+lba*512);return f.read(512*n)
    def rec(b):
        return {'type':b[0], 'addr':int.from_bytes(b[1:5],'little'), 'byte5':b[5], 'size':int.from_bytes(b[6:10],'little'), 'name':b[10:16].decode('ascii','replace')}
    m=sec(0);assert m[510:]==b'\x55\xaa'
    e=m[446:462];start,size=struct.unpack_from('<II',e,8)
    print('MBR',e.hex(' '),'type',hex(e[4]),'start',start,'size',size)
    assert e[4]==0x53 and start==63 and size==126976
    local=sec(start,2);print('local record',rec(local[:16]),'tail',local[-4:].hex(' '))
    if a.verify=='global':assert local==bytes(1024)
    if local[0]==1:
        r=rec(local[:16]);assert r['addr']==65 and r['size']==2564 and r['name']=='games '
        c=sec(r['addr'],2);print('collection tail',c[-4:].hex(' '))
        for i in range(2):
            d=rec(c[i*16:(i+1)*16]);print('disk',i+1,d,'data LBA',d['addr']+1,'last',d['addr']+d['size']-1)
            assert d['addr']==67+1281*i and d['size']==1281
        assert local[-2:]==b'\x54\xaa' and c[-4:]==b'TRT\xaa'
        trd=sec(68,1280);info=trd[8*256:9*256];print('Disk01 service sector',info[0xdf:0xfd].hex(' '))
        if a.verify=='final':
            assert info[0xe3]==0x16 and info[0xe7]==0x10 and int.from_bytes(info[0xe5:0xe7],'little')==2544
            assert sec(1349,1280)==bytes(655360)
    elif a.verify in ('collection','final'):raise AssertionError('missing collection')
    b=sec(2);print('LBA2 tail',b[-4:].hex(' '))
    for i in range(4):
        r=b[i*22:(i+1)*22];print('drive',chr(65+i),r.hex(' '),rec(r[:16]),r[16:22].decode('ascii','replace'))
        if a.verify=='final' and i<2:assert r[0]==1 and int.from_bytes(r[1:5],'little')==67+1281*i and r[16:22]==f'Disk0{i+1}'.encode()
        elif a.verify:assert r==bytes(22)
    print('LBA58 tail',sec(58)[-4:].hex(' '))
    for loc in (2,58):
        block=sec(loc);stored=int.from_bytes(block[508:510],'little');calc=mfs_crc(block[:508]);print(f'LBA{loc} CRC calculated={calc:04x} stored={stored:04x}')
        if a.verify:assert calc==stored and block[510:]==b'\x55\x41'
    f.seek(off);nz=[i for i,s in enumerate(iter(lambda:f.read(512),b'')) if any(s)]
    print('nonzero LBA:',nz)
    if a.verify:
        expected={'global':[0,2,58],'collection':[0,2,58,63,64,65,66],'final':[0,2,58,63,64,65,66,72]}[a.verify]
        assert nz==expected
    print('PASS' if a.verify else 'inspection complete')
