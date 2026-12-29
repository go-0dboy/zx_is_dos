"""Reproduce the 12 read-only comparisons, no real FDD/HDD and no ROM writes."""
from pathlib import Path
import tempfile,hashlib,sys,runpy,os,subprocess,re
r=Path(__file__).resolve().parent
base=Path(sys.argv[1]).resolve()
patch=runpy.run_path(str(r/'build-rom.py'))['patch']
with tempfile.TemporaryDirectory() as tmp:
 d=Path(tmp)
 src=d/'stock64.bin';src.write_bytes(base.read_bytes()[:65536])
 p=d/'candidate512.bin';patch(base,p);dst=d/'candidate64.bin';dst.write_bytes(p.read_bytes()[:65536])
 data=bytearray(hashlib.shake_256(b'lab54').digest(655360))
 data[2273:2281]=bytes([0,1,22,0,240,9,16,0]);data[2293:2301]=b'LAB54   '
 disk=d/'fixture.trd';disk.write_bytes(data)
 for mode in ['proxy','burst','direct']:
    for media in ['normal','missing','long','stall']:
        env={k:v for k,v in os.environ.items() if k not in ['BURST','DIRECT']}
        if mode!='proxy':env[mode.upper()]='1'
        q=subprocess.run([str(r/'probe'),str(base),str(dst if mode=='direct' else src),str(disk),str(r/'probe.bin'),media],env=env,cwd=d,capture_output=True,text=True,timeout=60,check=True)
        print(f'=== {mode} {media}\n{q.stdout}',end='',flush=True)
        match=re.search(r'STATUS=([0-9a-f]+) reason=(\d+) len=(\d+) data_reads=(\d+) FDC_read=(\d+) cmds=(\d+) diff=(\d+) halted=(\d+) steps=(\d+)',q.stdout)
        assert match and 'ROM_DIFF=0' in q.stdout
        st,why,n,read,cmd,ops,diff,halt,steps=match.groups();n,read,diff,halt=map(int,(n,read,diff,halt))
        if mode=='proxy':assert halt and st in ['e1','e2','e3','e4'] and n<256
        elif mode=='burst':
            if media=='normal':assert st=='a5' and n==read==256 and diff==0 and halt
            elif media=='missing':assert st=='e1' and read==0 and halt
            elif media=='long':assert st=='e5' and n==read==512 and halt
            else:assert st=='00' and read==8 and not halt
        elif media=='normal':assert st=='a5' and n==read==4096 and diff==0 and halt
        else:assert st=='e7' and halt and {'missing':'2','long':'4','stall':'1'}[media]==why
        assert disk.read_bytes()==data
