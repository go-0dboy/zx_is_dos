"""Negative confirmed-copy scenarios on independent synthetic images."""
from pathlib import Path
import tempfile,runpy,os,subprocess,hashlib,sys
r=Path(__file__).resolve().parent;m=Path(os.environ.get('MFS_MANAGER',r/'manager')).resolve()
f=runpy.run_path(str(m/'test-gap.py'));rec=f['rec']
base=Path(os.environ['LAB49_ROM512']).resolve();disks=list(m.glob('MFS-Pentagon-Lab-*.trd'));assert len(disks)==1;disk=disks[0]
with tempfile.TemporaryDirectory() as tmp:
 root=Path(tmp);rom=Path(os.environ['MFS_ROM512']).resolve()
 raw=bytearray(655360);raw[2273:2281]=bytes([0,1,22,0,240,9,16,0]);raw[2293:2301]=b'TESTDISK'
 source=root/'initial.hdi';f['create'](source,[f['pad'],rec(1,1024,1283,'trd'),f['ref']],False)
 with source.open('r+b') as out:
    out.seek(1025*512);out.write(rec(1,1026,1281,'Disk01').ljust(1020,b'\0')+b'TRT\xaa')
 for mode in (sys.argv[1:] or ['copy-cancel','copy-stale','copy-missing','copy-protected','copy-bootdisk']):
    d=root/mode;d.mkdir();hd=d/'drive.hdi';fl=d/'media.trd'
    subprocess.run(['cp','--sparse=always',source,hd],check=True);fl.write_bytes(raw)
    # Guard test: remove only the capability signature from a disposable ROM copy.
    # The normal ROM must support copying; expecting refusal on it is invalid.
    test_rom=rom
    if mode=='copy-stock':
        image=bytearray(rom.read_bytes())
        off=int(os.environ.get('MFS_ROM_SLOT','0'))*65536+0x8000+0x2840
        assert image[off:off+8]==b'MFS46VG9'
        image[off]^=1
        test_rom=d/'without-capability.rom';test_rom.write_bytes(image)
    q=subprocess.run([str(m/'copy-run'),str(base),str(test_rom),str(disk),str(hd),mode,'none' if mode=='copy-missing' else str(fl)],cwd=d,env={**os.environ,'LAB38_WRITE':'YES'},capture_output=True,text=True,timeout=180)
    assert q.returncode==0,(mode,q.stdout[-2000:],q.stderr)
    with source.open('rb') as a,hd.open('rb') as b:
        off=0
        while data:=a.read(1048576):
            expected=bytearray(data);target=1025*512+10
            if mode=='copy-stale' and off<=target<off+len(data):expected[target-off]=ord('x')
            assert b.read(len(data))==expected,(mode,off)
            off+=len(data)
        assert not b.read(1)
    assert fl.read_bytes()==raw
    print(mode,q.stdout.splitlines()[-1],flush=True)
