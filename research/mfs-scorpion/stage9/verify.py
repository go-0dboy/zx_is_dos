from pathlib import Path
import collections,hashlib,re,sys
root=Path(__file__).parent
def get(p):return (root/p).read_bytes()
def sha(d):return hashlib.sha256(d).hexdigest()
v=get('images/disk01.trd');assert len(v)==655360 and sha(v)=='8063fea5405be4c8dcdd3bcc0c0bacc3d2158f357e6a4350ddb621f503ef4a2c'
def ata(p,nr,nw):
    s=get('logs/'+p).decode()
    r=[int(x) for x in re.findall(r'ATA Read LBA=(\d+)',s)]
    w=[int(x) for x in re.findall(r'ATA Write LBA=(\d+)',s)]
    assert len(r)==nr and len(w)==nw,(p,len(r),len(w))
    return r,w
for p,nr in [('clone.ata',6110),('write.ata',9553)]:
    _,w=ata(p,nr,2564)
    assert collections.Counter(w)==collections.Counter({2:4,**{i:2 for i in range(33283,34563)}})
    print(p,'2560 data writes in Disk01; 4 writes MOA.')
t=get('logs/clone.log').decode()
assert 'Copy finished tracks=160 ATA WRITE commands=2560' in t
assert len(re.findall(r'track=\d+ op=[14] diff=0',t))==320
for p in ('cold','cold-nav'):
    ata(p+'.ata',67,0)
    s=get('logs/'+p+'.log').decode()
    assert 'STAGE seen=1 diff=0' in s and 'ATA_WRITES=0' in s and 'ide+6 channel=9fff len=1629' in s
    assert all(f'{dev} maps to 2' in s for dev in 'SQT')
assert 'Copy image' not in t # direct API experiment separate from Navigator
if len(sys.argv)==2:
    p=Path(sys.argv[1])
    formatted=(p/'formatted.hdi').read_bytes()
    assert sha(formatted)=='107f6b60d5718281b106c9c80bb6822305aeb4edb423d19afea230f842f8c18c'
    original=(p/'../stage8/boot-bounds-v2.hdi').read_bytes();assert sha(original)=='826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137'
    # Restore the original formatted image using the two actual captured sectors.
    f=bytearray(original)
    for lba in (2,33287):
        i=512+lba*512;f[i:i+512]=get(f'images/formatted-LBA{lba}.bin')
    assert f==formatted
    del f,original
    off=512+33283*512;end=off+655360
    for name,before,h,afterboot in [
       ('cloned.hdi','formatted.hdi','98324c8a8726740b683a253d271ca1600a88e80bdb962b8f87e1dac52afce671','cold-after-clone/check.hdi'),
       ('nav-write.hdi','mixed.hdi','266fc11a4c0a217c80dc3af5b2f42005ca91ce88c6aa5b0002f2e4dfeea69770','cold-after-nav/check.hdi')]:
        a=(p/before).read_bytes();b=(p/name).read_bytes()
        assert sha(b)==h and b[off:end]==v
        assert a[:off]==b[:off] and a[end:]==b[end:]
        assert sha((p/afterboot).read_bytes())==h
        print(name,'entire disk outside Disk01 equal; boot hash unchanged')
        del a,b
print('Lab09 results verified.')
