from pathlib import Path
import hashlib,struct,re
r=Path(__file__).parent
def sector(f,n):
    f.seek(512+n*512);return f.read(512)
def desc(d):
    return d[0],struct.unpack_from('<I',d,1)[0],struct.unpack_from('<I',d,6)[0],d[10:16]
with (r/'images/cf.hdi').open('rb') as f,(r/'images/trace.hdi').open('rb') as g:
    assert struct.unpack('<8I',f.read(32))==(0,0,512,980*16*32*512,512,32,16,980)
    s=sector(f,0); assert s[450]==0x53 and struct.unpack_from('<II',s,454)==(32,499712)
    t=sector(f,32)
    assert [desc(t[i:i+16]) for i in range(0,48,16)]==[(4,34,990,b'pad   '),(3,1024,32256,b'system'),(1,33280,2564,b'games ')]
    assert sector(g,32)[16]==0x83 and sector(g,0)[446]==0x80
    f.seek(512+1024*512);assert not any(f.read(32256*512))
    assert f.seek(0,2)==512+501760*512
    assert g.seek(0,2)==f.tell()
log=(r/'logs/driver.ata').read_text()
w=list(map(int,re.findall(r'ATA Write LBA=(\d+)',log)))
rr=list(map(int,re.findall(r'ATA Read LBA=(\d+)',log)))
assert len(w)==840 and min(w)==1024 and max(w)==33279 and rr.count(33280)==3
log=(r/'logs/driver.log').read_text()
assert log.count('read=56 write_restore=56')==3
assert log.count('BOUNDARY: read logical block 64512 succeeds')==3
with (r/'images/cf.hdi').open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='9925f9109715ee9159340c31b8fc8d693e57995d689dfbdc603f5d15e9e196f9'
print('Verified layout, activation, zeroed SYSTEM, ATA write bounds, out-of-bounds reads and baseline SHA256.')
