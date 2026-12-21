from pathlib import Path
import hashlib, re, sys, shutil
root = Path(__file__).resolve().parent
def sha(data): return hashlib.sha256(data).hexdigest()
def get(name): return (root/name).read_bytes()
v=get('images/connected-volume.raw')
assert len(v)==1048576 and v[125:128]==b'KAY'
assert sha(v)=='9b919f38b360017d773a8d60e2bcdf6023ff27839d2db6c14029459116e2c687'
for name,h,n in [
 ('ide+6-bounds.blk','cb025aa2767842260d7968ce91b56cf62015af2b50bb2305290156bcda47a11d',1629),
 ('ide+6-profile.blk','057047c76677e7ef30a4474d495db46346537b98f71cda4438bc9f5323e63204',1629),
 ('saved-kernel.bin','97eb0e1be53fda6c0a7cf51fb09ff07327e3957071e35fb74ec143fe176679ae',25600)]:
    data=get('images/'+name); assert len(data)==n and sha(data)==h
def ata(name,r,w,lo,hi):
    log=get(name).decode()
    reads=[int(x) for x in re.findall(r'ATA Read LBA=(\d+)',log)]
    writes=[int(x) for x in re.findall(r'ATA Write LBA=(\d+)',log)]
    assert len(reads)==r and len(writes)==w, (name,len(reads),len(writes))
    assert all(lo<=x<=hi for x in reads+writes)
    print(name,'read',r,'write',w)
ata('logs/profile-v2.ata',789,846,1024,33279)
ata('logs/install-v2/install.ata',129,60,1024,33279)
ata('logs/cold-boot-final/cold.ata',67,0,0,2662)
cold=get('logs/cold-boot-final/cold.log').decode()
assert 'STAGE seen=1 diff=0' in cold and 'ATA_WRITES=0' in cold
assert 'ide+6 channel=9fff len=1629' in cold and all(f'{x} maps to 2' in cold for x in 'SQT')
assert '16 negative cases PASS' in get('logs/profile-negative-v2.log').decode()
lines=[x for x in get('logs/install-v2/install.log').decode().split('\n') if x.startswith('COMMAND')]
assert len(lines)==6 and all(not (int(re.search(r' F=([0-9a-f]{2})',x)[1],16)&1) for x in lines)
assert len(sys.argv) in (1,3)
if len(sys.argv)==3:
    src,dst=map(Path,sys.argv[1:]); assert src.is_file() and not dst.exists()
    assert src.stat().st_size==256901632
    with src.open('rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()=='04afa879c6bd50239b23e9e0516c36c9ca8512b490afda56c89d407f3010b679'
    with src.open('rb') as f,dst.open('xb') as o:
        while chunk:=f.read(1024*1024):
            if any(chunk): o.write(chunk)
            else: o.seek(len(chunk),1)
        o.truncate(src.stat().st_size); o.seek(512+1024*512); o.write(v)
    with dst.open('rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()=='826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137'
    print('Recovered HDI hash matches.')
print('Archived results verified.')
