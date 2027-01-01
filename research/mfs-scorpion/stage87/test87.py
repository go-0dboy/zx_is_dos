"""Synthetic MFS assignment sectors and byte-for-byte ROM API tests."""
from pathlib import Path
import sys,hashlib,os,struct,tempfile,subprocess,runpy
r=Path(__file__).resolve().parent
build=runpy.run_path(str(r/'build-lab87.py'))
f=runpy.run_path(str(r.parent/'stage85/manager/test-gap.py'))
rec=f['rec']
def data(drive):
    raw=bytearray(b''.join(hashlib.shake_256(bytes([drive])+i.to_bytes(2,'little')).digest(256) for i in range(2560)))
    raw[:2048]=bytes(2048);raw[2048:2304]=bytes(256);raw[2273:2281]=bytes([0,1,22,0,240,9,16,0]);raw[2293:2301]=f'LAB87-{drive:02d}'.encode()
    return bytes(raw)
def fixtures(p,variant='valid'):
    start=65530 if variant=='high-lba' else 1024;children=[rec(1,start+2+i*1281,1281,f'Disk0{i+1}') for i in range(4)]
    parent=rec(1,start,2+4*1281,'games')
    f['create'](p,[f['pad'],parent],False)
    mounts=bytearray(512)
    for i,child in enumerate(children):
        # actual ProfROM record layout: type, child LBA, active flag, size,
        # parent name (6), child name (6)
        mounts[i*22:(i+1)*22]=child[:5]+b'\x80'+child[6:10]+b'games '+child[10:]
    if variant=='empty':mounts[:22]=bytes(22)
    if variant=='invalid-type':mounts[0]=3
    if variant=='invalid-size':mounts[6]=2
    if variant=='invalid-flag':mounts[5]=0
    if variant=='invalid-low':struct.pack_into('<I',mounts,1,32)
    if variant=='overflow':struct.pack_into('<I',mounts,1,0x0fffff00)
    if variant=='out-of-media':struct.pack_into('<I',mounts,1,f['cap']+10)
    mounts[508:510]=struct.pack('<H',build['crc'](mounts[:508]));mounts[510:]=b'\x55\x41'
    if variant in ('stale-lba','stale-parent','stale-child'):
        if variant=='stale-lba':struct.pack_into('<I',mounts,1,start+2+1281)
        if variant=='stale-parent':mounts[10:16]=b'other '
        if variant=='stale-child':mounts[16:22]=b'other '
        mounts[508:510]=struct.pack('<H',build['crc'](mounts[:508]))
    if variant=='bad-crc':mounts[508]^=1
    if variant=='bad-marker':mounts[510]^=1
    with p.open('r+b') as out:
        out.seek(3*512);out.write(mounts)
        out.seek((start+1)*512);out.write(b''.join(children).ljust(1020,b'\0')+b'TRT\xaa')
        for i in range(4):
            out.seek((start+2+i*1281+2)*512);out.write(data(i))
        def patch(lba,offset,value):
            out.seek((lba+1)*512+offset);out.write(value)
        if variant=='root-marker':patch(33,510,b'xx')
        if variant=='child-marker':patch(start+1,508,b'xxxx')
        if variant=='root-overlap':patch(32,17,struct.pack('<I',start-1))
        if variant=='child-overlap':patch(start,17,struct.pack('<I',start+2+1280))
        if variant=='child-size':patch(start,16+6,struct.pack('<I',1282))
        if variant=='child-flag':patch(start,16+5,b'\x80')
        if variant=='duplicate-child':patch(start,16+10,b'Disk01')
        if variant=='duplicate-parent':patch(32,32,rec(1,start+2+4*1281,2,'games'))
        if variant=='hole-child':patch(start,16,bytes(16))
        if variant=='mbr-marker':patch(0,510,b'xx')
        if variant=='mbr-duplicate':patch(0,462,b'\0'*4+b'\x53'+b'\0'*3+struct.pack('<II',f['cap']-32,1))
        if variant=='mbr-overlap':patch(0,462,b'\0'*4+b'\x0b'+b'\0'*3+struct.pack('<II',33,1))
        if variant=='mbr-capacity':patch(0,458,struct.pack('<I',f['cap']))
        if variant=='mbr-short':patch(0,458,struct.pack('<I',1))
        if variant=='mbr-service':patch(0,454,struct.pack('<I',56))
        if variant=='mbr-type':patch(0,450,b'\x07')
        if variant=='mbr-flag':patch(0,446,b'\x01')
        if variant=='child-outside':patch(start,49,struct.pack('<I',start+2+4*1281))
        if variant=='dirty-child-tail':patch(start,64+1,b'\x01')
    return p
def run(rom,mode,drive,track,sector,count,cmd=5,variant='valid',floppy=False,expected=None,expect_fdc=False,missing=False):
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        hdi=fixtures(d/'test.hdi',variant) if not missing else None
        hdi_hash=hashlib.file_digest(hdi.open('rb'),'sha256').hexdigest() if hdi else None
        fl=d/'disk.trd'
        if floppy:fl.write_bytes(data(drive))
        q=subprocess.run([str(r/'api-run'),str(rom),str(fl) if floppy else '-',str(hdi) if hdi else '-',str(drive),str(track),str(sector),str(count),str(cmd)],cwd=d,capture_output=True,text=True,timeout=120)
        if q.returncode:raise AssertionError((mode,q.returncode,q.stdout,q.stderr))
        line=q.stdout.splitlines()[-1]
        if 'RETURN pc=8003' not in line:raise AssertionError(q.stdout)
        import re
        bc=int(re.search(r'BC=([0-9a-f]+)',line)[1],16)
        assert bc==(0 if expected is not None else 7),(mode,line,q.stdout)
        if expected is not None and not expect_fdc:
            start=65530 if variant=='high-lba' else 1024
            first=track*16+sector
            reads=[int(v) for v in re.findall(r'ATA READ LBA=(\d+)',q.stdout)]
            want=[2,0,32,33,start,start+1]+list(dict.fromkeys(start+3+drive*1281+(first+i)//2 for i in range(count)))
            assert reads==want,(mode,reads,want)
            assert f'ATA_READ={len(want)} ' in line and 'ATA_IDENTIFY=1 ' in line and f'ATA_DATA={512*(len(want)+1)}' in line
        if expected is None:
            import re
            reads=[int(v) for v in re.findall(r'ATA READ LBA=(\d+)',q.stdout)]
            assert set(reads)<= {2,0,32,33,1024,1025,65530,65531},(mode,reads)
        assert (d/'output.bin').read_bytes()==(expected if expected is not None else b'\xcc'*(count*256)),(mode,q.stdout)
        assert ('FDC_PORT=0 ' in line)==(not expect_fdc),(mode,line)
        if hdi:assert hashlib.file_digest(hdi.open('rb'),'sha256').hexdigest()==hdi_hash
        if floppy:assert fl.read_bytes()==data(drive)
        print(mode,'PASS',line,flush=True)
if __name__=='__main__':
    rom=Path(sys.argv[1]).resolve()
    c=[('a-even',0,0,8,1,5,'valid',False,data(0)[8*256:9*256],False,False),
       ('b-odd',1,0,9,1,5,'valid',False,data(1)[9*256:10*256],False,False),
       ('c-track-cross',2,1,15,3,5,'valid',False,data(2)[31*256:34*256],False,False),
       ('d-last',3,159,15,1,5,'valid',False,data(3)[2559*256:],False,False),
       ('invalid-track',0,160,0,1),('invalid-sector',0,0,16,1),('overrun',0,159,15,2),
       ('write-refused',0,0,8,1,6),('bad-crc',0,0,8,1,5,'bad-crc'),
       ('bad-marker',0,0,8,1,5,'bad-marker'),('bad-type',0,0,8,1,5,'invalid-type'),
       ('bad-flag',0,0,8,1,5,'invalid-flag'),('bad-size',0,0,8,1,5,'invalid-size'),
       ('service-area',0,0,8,1,5,'invalid-low'),('lba28-overflow',0,0,8,1,5,'overflow'),
       ('missing-hdd',0,0,8,1,5,'valid',False,None,False,True),
       ('high-lba',0,0,8,2,5,'high-lba',False,data(0)[8*256:10*256],False,False),
       ('outside-media',0,0,8,1,5,'out-of-media'),
       ('physical-a',0,0,8,2,5,'empty',True,data(0)[8*256:10*256],True,False)]
    c += [(v,0,0,8,1,5,v) for v in ('stale-lba','stale-parent','stale-child','root-marker','child-marker','root-overlap','child-overlap','child-size','child-flag','duplicate-child','duplicate-parent','hole-child','mbr-marker','mbr-duplicate','mbr-overlap','mbr-capacity','mbr-short','mbr-service','mbr-type','mbr-flag','child-outside','dirty-child-tail')]
    c += [('paired-even',0,0,8,4,5,'valid',False,data(0)[8*256:12*256],False,False),('odd-four',0,0,9,4,5,'valid',False,data(0)[9*256:13*256],False,False)]
    for args in c:
        if len(sys.argv)<=2 or args[0] in sys.argv[2:]:run(rom,*args)
