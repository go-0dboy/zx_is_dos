#!/usr/bin/env python3
"""Execute actual Z80 parser on CrocodileV3, all images disposable/read-only."""
from pathlib import Path
import hashlib,shutil,struct,subprocess,os,re,json,sys
root=Path(__file__).resolve().parent
ref=Path(sys.argv[1]).resolve(); rw=Path(sys.argv[2]).resolve();rom=Path(sys.argv[3]).resolve()
out=root/'suite';out.mkdir(exist_ok=True)
assert ref.stat().st_size==rw.stat().st_size
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
original=sha(ref);original_rw=sha(rw);original_rom=sha(rom)
assert original=='5bd58e85399a8ed2e62206b55e94fe7627a1b7e250f588368320ad0f8a65002d'
assert original_rw=='c0df0155ffff863dcae20d9883ebe1312413832ca655264731fe10ca2c87bd31'
assert original_rom=='96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97'
def sec(p,lba):
    with p.open('rb') as f:f.seek((lba+1)*512);return f.read(512)
def edit(p,lba,fn):
    data=bytearray(sec(p,lba));fn(data)
    with p.open('r+b') as f:f.seek((lba+1)*512);f.write(data)
def crc(data):
    tab=[]
    for n in range(256):
        w=n<<8
        for _ in range(8):w=((w<<1) ^ (0x1021 if w & 0x8000 else 0))&65535
        tab.extend((w&255,w>>8))
    d=e=255
    for v in data:
        i=v^e
        e=d^tab[i];d=tab[i+1]
    return e|(d<<8)
def fix_crc(b):struct.pack_into('<H',b,508,crc(b[:508]))
def copy_image(src,name):
    p=out/(name+'.hdi')
    subprocess.run(['cp','--sparse=always',str(src),str(p)],check=True)
    return p
def run(name,src,drive,track,sector,status,reads,expected_lba=None,alter=None):
    p=copy_image(src,name)
    if alter:alter(p)
    before=sha(p)
    env={**os.environ,'MFS_DRIVE':str(drive),'MFS_TRACK':str(track),'MFS_SECTOR':str(sector)}
    exe=root/'headless/xpeccy-headless'
    d=out/(name+'.ram')
    r=subprocess.run([str(exe),'mfs-pent',str(rom),str(p),str(root/'probe.bin'),str(d)],env=env,capture_output=True,text=True,check=True)
    (out/(name+'.log')).write_text(r.stdout)
    (out/(name+'.ata')).write_text(r.stderr)
    raw=d.read_bytes()
    assert len(raw)==16384
    st,phase=raw[0x1000:0x1002]
    assert st==status,(name,st,status,r.stdout)
    assert 'halted=1' in r.stdout and 'rejected=0' in r.stdout,r.stdout
    assert sha(p)==before,name+' changed image'
    cmd=re.findall(r'command=([0-9a-f]{2}) head=([0-9a-f]{2}) cyl=([0-9a-f]{4}) sec=([0-9a-f]{2})',r.stderr)
    lbas=[(int(h,16)&15)*2**24+int(c,16)*256+int(s,16) for a,h,c,s in cmd if a=='20']
    assert len(lbas)==reads and all(a in ('20','ec') for a,*_ in cmd) and sum(a=='ec' for a,*_ in cmd)==1,(name,lbas,r.stderr)
    if status==0xa5:
        assert lbas[-1]==expected_lba,(name,lbas,expected_lba)
        half=(track*16+sector)%2
        expected=sec(p,expected_lba)[half*256:half*256+256]
        assert raw[0x3000:0x3100]==expected,name+' data mismatch'
        assert raw[0x1005]==half
        assert raw[0x2e00:0x3000]==sec(p,expected_lba)
        assert raw[0x1040]==1
        assert raw[0x1030]==1
        assert raw[0x1031:0x1035]==raw[0x1041:0x1045]
    print(f'{name:20} PASS status={st:02X} phase={phase:02X} read_lbas={lbas} SHA256={before}',flush=True)
    # no need to retain dozens of disposable images
    p.unlink()
# Original, genuine ProfROM image
run('original_A',ref,0,0,8,0xa5,7,72)
run('original_B',ref,1,0,8,0xa5,7,1353)
run('unmounted_C',ref,2,0,8,0xe3,4)
run('unmounted_D',ref,3,0,8,0xe3,4)
# Data written by Lab03 Scorpion TR-DOS C=6
for sector in range(6):
    run(f'rw_A_track1_sec{sector}',rw,0,1,sector,0xa5,7,76+sector//2)
run('last_sector_A',ref,0,159,15,0xa5,7,1347)
run('last_sector_B',ref,1,159,15,0xa5,7,2628)
run('invalid_track',ref,0,160,0,0xe7,6)
run('invalid_sector',ref,0,1,16,0xe7,6)
run('bad_mbr_signature',ref,0,0,8,0xe2,1,alter=lambda p:edit(p,0,lambda b:b.__setitem__(510,0)))
run('bad_mbr_type',ref,0,0,8,0xe2,1,alter=lambda p:edit(p,0,lambda b:b.__setitem__(450,0)))
run('bad_mbr_extent',ref,0,0,8,0xe4,1,alter=lambda p:edit(p,0,lambda b:struct.pack_into('<I',b,458,0xffffffff)))
run('bad_mount_crc',ref,0,0,8,0xe3,4,alter=lambda p:edit(p,2,lambda b:b.__setitem__(16,b[16]^1)))
run('bad_local_extent',ref,0,0,8,0xe4,4,alter=lambda p:edit(p,63,lambda b:struct.pack_into('<I',b,1,1)))
run('bad_collection_name',ref,0,0,8,0xe5,4,alter=lambda p:edit(p,63,lambda b:b.__setitem__(10,ord('X'))))
run('bad_disk_size',ref,0,0,8,0xe6,6,alter=lambda p:edit(p,65,lambda b:struct.pack_into('<I',b,6,1280)))
run('bad_disk_name',ref,0,0,8,0xe6,6,alter=lambda p:edit(p,65,lambda b:b.__setitem__(10,ord('X'))))
# high-LBA synthetic relocation; NOT an image emitted by ProfROM.
rel=out/'relocated.hdi';delta=65536
with rw.open('rb') as f,rel.open('wb') as g:
    g.write(f.read(512));g.truncate(rw.stat().st_size)
    for lba in [0,2,58]:
        f.seek((lba+1)*512);g.seek((lba+1)*512);g.write(f.read(512))
    f.seek(64*512);g.seek((64+delta)*512);g.write(f.read(2566*512))
def move_mbr(b):
    struct.pack_into('<II',b,454,63+delta,60000)
def move_mount(b):
    for i in (0,22):
        n=struct.unpack_from('<I',b,i+1)[0];struct.pack_into('<I',b,i+1,n+delta)
    fix_crc(b)
def move_local(b):struct.pack_into('<I',b,1,65+delta)
def move_collection(b):
    for i in (0,16):
        n=struct.unpack_from('<I',b,i+1)[0];struct.pack_into('<I',b,i+1,n+delta)
edit(rel,0,move_mbr);edit(rel,2,move_mount);edit(rel,63+delta,move_local);edit(rel,65+delta,move_collection)
run('relocated_A_odd',rel,0,1,1,0xa5,7,76+delta)
run('relocated_B_last',rel,1,159,15,0xa5,7,2628+delta)
rel.unlink()
assert (sha(ref),sha(rw),sha(rom))==(original,original_rw,original_rom)
print('ALL 24 cases passed; three inputs unchanged')
