"""Check the same real reference HDI saved by the ProfROM Lab02 stand."""
from pathlib import Path
import sys,hashlib,subprocess,zipfile,tempfile,runpy,struct
r=Path(__file__).resolve().parent
b=runpy.run_path(str(r/'build-lab87.py'));crc=b['crc']
rom=Path(sys.argv[1]).resolve();archive=Path(sys.argv[2]).resolve()
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp);p=d/'reference.hdi'
    with zipfile.ZipFile(archive) as z:
        for name in ('global-only','collection-only','local'):
            with z.open('images/'+name+'.hdi') as f:
                f.read(1536);s=f.read(512)
            assert s[510:]==b'\x55\x41' and crc(s[:508])==struct.unpack_from('<H',s,508)[0]
            print(name,'mount table CRC PASS',flush=True)
        with z.open('images/local.hdi') as f,p.open('wb') as out:
            while chunk:=f.read(1024*1024):out.write(chunk)
    original=hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
    with p.open('rb') as f:
        f.seek(3*512);mounts=f.read(512)
        for drive in [0,1]:
            entry=mounts[22*drive:22*drive+22]
            assert entry[0]==1 and entry[5]==128
            start=struct.unpack_from('<I',entry,1)[0]
            f.seek((start+2)*512+8*256)
            expected=f.read(512)
            q=subprocess.run([str(r/'api-run'),str(rom),'-',str(p),str(drive),'0','8','2','5'],cwd=d,capture_output=True,text=True,timeout=120)
            assert q.returncode==0,(q.stdout,q.stderr)
            line=q.stdout.splitlines()[-1]
            assert 'BC=0000' in line and 'FDC_PORT=0 ' in line and 'ATA_READ=7 ' in line and 'ATA_IDENTIFY=1 ' in line
            import re
            assert [int(v) for v in re.findall(r'ATA READ LBA=(\d+)',q.stdout)]==[2,0,63,64,65,66,start+5]
            assert (d/'output.bin').read_bytes()==expected
            print('reference',chr(65+drive),'PASS',line,flush=True)
    assert hashlib.file_digest(p.open('rb'),'sha256').hexdigest()==original
