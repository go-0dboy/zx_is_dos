#!/usr/bin/env python3
"""Conservative offline fixture/config generator. Reads ordinary HDI only; never writes it.
Supports single MFS primary, proven 16-byte local table, cylinder-aligned IsDOS.
Not an on-machine MFS parser or automatic media identity check.
"""
import argparse,hashlib,json,struct
from pathlib import Path
from moa_crc import mfs_crc
def require(cond,msg):
    if not cond: raise ValueError(msg)
def get_profile(path,mapping):
    require(path.is_file(),'regular HDI required')
    with path.open('rb') as f:
        h=f.read(32)
        require(len(h)==32,'short HDI')
        _,_,off,dsize,bps,spt,heads,cyl=struct.unpack('<8I',h)
        total=spt*heads*cyl; bpc=spt*heads
        require(bps==512 and off in (512,4096) and 1<=spt<=63 and 1<=heads<=16 and 1<=cyl<=2048 and dsize==total*512 and path.stat().st_size==off+dsize,'unsupported geometry/size')
        def sec(lba,n=1):
            require(0<=lba and lba+n<=total,'sector out of disk')
            f.seek(off+512*lba);x=f.read(512*n);require(len(x)==512*n,'short sector');return x
        m=sec(0);require(m[510:]==b'\x55\xaa','MBR signature')
        require(m[446] in (0,128) and m[450]==0x53 and not any(m[462:510]),'exactly one primary MFS required')
        start,size=struct.unpack_from('<II',m,454)
        require(start>=3 and size>=3 and start+size<=total,'MFS extent')
        require(not any(start<=n<start+2 for n in (0,2,58)),'table overlaps reserved sector')
        for n in (2,58):
            x=sec(n);require(x[510:]==b'\x55\x41' and mfs_crc(x[:508])==int.from_bytes(x[508:510],'little'),f'MOA LBA{n} CRC')
        t=sec(start,2);require(t[-2:]==b'\x54\xaa' and not any(t[-16:-2]),'unsupported table tail')
        parts=[]
        for i in range(63):
            r=t[i*16:i*16+16];typ=r[0]
            if typ==0:
                require(not any(r),'nonzero unused record');continue
            kind=typ&127
            require(kind in (1,2,3,4) and r[5]==0 and (typ<128 or kind==3),'unknown descriptor')
            pos=struct.unpack_from('<I',r,1)[0];n=struct.unpack_from('<I',r,6)[0]
            require(n>0 and pos>=start+2 and pos+n<=start+size,'partition outside MFS')
            require(kind==4 or not any(pos<=x<pos+n for x in (0,2,58)),'data partition overlaps reserved sector')
            parts.append((i,typ,pos,n,r[10:16]))
        ordered=sorted(parts,key=lambda p:p[2])
        for a,b in zip(ordered,ordered[1:]): require(a[2]+a[3]<=b[2],'overlap')
        by_index={p[0]:p for p in parts}
        require(mapping and len(set(mapping.values()))==len(mapping),'no mapping or duplicate partition')
        devices={}
        for dev,i in mapping.items():
            require(0<=dev<8 and i in by_index,'invalid device/partition')
            index,typ,pos,n,name=by_index[i]
            require(typ&127==3 and pos%bpc==0 and 1<=n*2<=65528,'not a supported cylinder-aligned IsDOS partition')
            devices[dev]=(pos//bpc,n*2)
        return (heads,spt,bpc*2,devices)
def configure(data,sym,profile):
    require(hashlib.sha256(data).hexdigest()=='cb025aa2767842260d7968ce91b56cf62015af2b50bb2305290156bcda47a11d','wrong guarded driver')
    o=lambda k:sym[k]-0x1000
    p=bytearray(data)
    hd,sc,bpc,devices=profile
    struct.pack_into('<BB',p,0x10,hd,sc);struct.pack_into('<H',p,0x22,bpc)
    struct.pack_into('<BBH',p,o('profile_hs'),hd,sc,bpc)
    for dev,(cyl,blocks) in devices.items():
        struct.pack_into('<H',p,0x12+2*dev,cyl)
        struct.pack_into('<HH',p,o('profile_devices')+4*dev,cyl,blocks)
    return bytes(p)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('image',type=Path);a.add_argument('driver',type=Path);a.add_argument('symbols',type=Path);a.add_argument('output',type=Path)
    a.add_argument('mapping',nargs='+',help='device:zero-based local descriptor index')
    a=a.parse_args()
    pairs=[tuple(map(int,x.split(':'))) for x in a.mapping]
    require(len(pairs)==len(dict(pairs)),'duplicate device')
    prof=get_profile(a.image,dict(pairs));data=configure(a.driver.read_bytes(),json.loads(a.symbols.read_text()),prof)
    with a.output.open('xb') as f:f.write(data)
    print('profile',prof,'SHA256',hashlib.sha256(data).hexdigest())
