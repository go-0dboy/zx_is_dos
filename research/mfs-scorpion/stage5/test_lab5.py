#!/usr/bin/env python3
from pathlib import Path
import hashlib,os,re,subprocess,sys,shutil
root=Path(__file__).resolve().parent
rom,ref,rw=map(lambda p:Path(p).resolve(),sys.argv[1:4])
suite=root/'suite';suite.mkdir(exist_ok=True)
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
originals=(sha(rom),sha(ref),sha(rw))
assert originals==('96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97','5bd58e85399a8ed2e62206b55e94fe7627a1b7e250f588368320ad0f8a65002d','c0df0155ffff863dcae20d9883ebe1312413832ca655264731fe10ca2c87bd31')
patched=root/'experimental.rom'
if not patched.exists():subprocess.run([sys.executable,str(root/'patch-rom.py'),str(rom),str(patched)],check=True)
assert sha(patched)=='1dfcadad729e0b85680f83142f90460fbb998d4ec57ac02729e16bec525ff794'
assert sha(root/'probe.bin')=='e0678690463a17b618803c26e79d3b43ff4518c04d07db158c5ba42af3c0014a'
def diskbytes(image,drive,track,sector,count):
    assert drive in (0,1)
    # Confirmed data start in genuine Lab02/Lab03 image: A LBA68, B LBA1349.
    offset=(1+(68 if drive==0 else 1349))*512+(track*16+sector)*256
    with image.open('rb') as f:f.seek(offset);return f.read(count*256)
floppy=suite/'C.trd';floppy.write_bytes(diskbytes(rw,0,0,0,2560));floppyhash=sha(floppy)
def run(name,image,drive,track,sector,count,exp_stat,exp_c,expected=None,src_rom=patched,dest=0x6000,cmd=5,read_count=None,modify=None):
    hd=suite/(name+'.hdi')
    subprocess.run(['cp','--sparse=always',str(image),str(hd)],check=True)
    if modify:
        with hd.open('r+b') as f:modify(f)
    h=sha(hd)
    env={**os.environ,'DRIVE':str(drive),'TRACK':str(track),'SECTOR':str(sector),'COUNT':str(count),'DEST':str(dest),'CMD':str(cmd)}
    dump=suite/(name+'.ram')
    r=subprocess.run([str(root/'headless/xpeccy-headless'),'l5',str(src_rom),str(hd),str(root/'probe.bin'),str(dump),str(floppy)],env=env,capture_output=True,text=True,check=True)
    (suite/(name+'.log')).write_text(r.stdout);(suite/(name+'.ata')).write_text(r.stderr)
    end=r.stdout.splitlines()[-1];assert end.startswith('END '),end
    state=dict(x.split('=') for x in end.split()[1:])
    assert state['SP']=='bff0' and state['page']=='10' and state['DOS']=='0' and state['halted']=='1' and state['mark']=='a5', (name,end)
    assert state['api']=='1' and state['exit']=='1' and state['rejected']=='0' and state['fdc_writes']=='0', (name,end)
    assert int(state['status'],16)==exp_stat and int(state['BC'],16)==exp_c,(name,end)
    assert state['dispatch']==('1' if src_rom==patched else '0')
    assert state['bridge']==('1' if src_rom==patched and drive<2 else '0')
    assert state['old']==('1' if drive>=2 else '0')
    data=dump.read_bytes();assert len(data)==49152 and data[0x5101]==0xa5
    if expected is not None:assert data[dest-0x4000:dest-0x4000+len(expected)]==expected,name
    if read_count is not None:assert int(state['reads'])==read_count,(name,end)
    if drive>=2:assert int(state['reads'])==0 and int(state['identify'])==0,(name,end)
    if drive<2:assert state['fdc_cmds']=='0',(name,end)
    cmds=re.findall(r'ATA command=([0-9a-f]{2}) head=([0-9a-f]{2}) cyl=([0-9a-f]{4}) sec=([0-9a-f]{2})',r.stderr)
    assert all(c in ('ec','20') for c,*_ in cmds)
    if drive<2 and exp_stat==0xa5 and count and expected is not None:
        reads=[(int(hd,16)&15)*2**24+int(cy,16)*256+int(sc,16) for cmd,hd,cy,sc in cmds if cmd=='20']
        expected_lbas=[(68 if drive==0 else 1349)+(track*16+sector+i)//2 for i in range(count)]
        assert reads[6::7]==expected_lbas,(name,reads,expected_lbas)
    assert sha(hd)==h and sha(floppy)==floppyhash
    hd.unlink()
    print(name,'PASS',end,flush=True)
    return data,r.stderr
# genuine Lab02 A/B
run('original_A',ref,0,0,8,1,0xa5,0,diskbytes(ref,0,0,8,1),read_count=7)
run('original_B',ref,1,0,8,1,0xa5,0,diskbytes(ref,1,0,8,1),read_count=7)
run('profrom_written_A',rw,0,1,0,6,0xa5,0,diskbytes(rw,0,1,0,6),read_count=42)
run('cross_track_A',rw,0,0,15,3,0xa5,0,diskbytes(rw,0,0,15,3),read_count=21)
run('last_B',ref,1,159,15,1,0xa5,0,diskbytes(ref,1,159,15,1),read_count=7)
run('zero_count_A',ref,0,0,8,0,0xa5,0,b'\xcc'*256,read_count=0)
run('bad_track_A',ref,0,160,0,1,0xe7,6,b'\xcc'*256,read_count=6)
run('bad_sector_A',ref,0,1,16,1,0xe7,6,b'\xcc'*256,read_count=6)
run('write_denied_A',rw,0,1,1,1,0xe8,6,b'\xcc'*256,cmd=6,read_count=0)
run('write_denied_B',rw,1,1,1,1,0xe8,6,b'\xcc'*256,cmd=6,read_count=0)
run('dest_too_high',ref,0,0,8,1,0xe8,6,None,dest=0x8000,read_count=0)
run('dest_cross_boundary',ref,0,0,8,2,0xe8,6,b'\xcc'*256,dest=0x7f00,read_count=0)
run('excess_count',ref,0,0,8,33,0xe8,6,b'\xcc'*256,read_count=0)
def crc_error(f):f.seek(3*512+16);x=f.read(1);f.seek(-1,1);f.write(bytes([x[0]^1]))
run('bad_MOA_CRC',ref,0,0,8,1,0xe3,6,b'\xcc'*256,read_count=4,modify=crc_error)
# physical FDD C and RAM-disk D: matched control and patched outputs.
expected_c=diskbytes(rw,0,1,1,2)
c0,ct0=run('FDD_C_original',rw,2,1,1,2,0xcc,0,expected_c,src_rom=rom,read_count=0)
c1,ct1=run('FDD_C_patched',rw,2,1,1,2,0xcc,0,expected_c,read_count=0)
assert c0==c1 and ct0==ct1
d0,dt0=run('RAM_D_original',rw,3,1,0,2,0xcc,0,src_rom=rom,read_count=0)
d1,dt1=run('RAM_D_patched',rw,3,1,0,2,0xcc,0,read_count=0)
assert d0==d1 and dt0==dt1 and d0[0x2000:0x2200]!=b'\xcc'*512
assert (sha(rom),sha(ref),sha(rw))==originals
print('ALL 18 runs passed; both C/D 48KiB RAM dumps and I/O command traces identical to stock; original inputs unchanged',flush=True)
