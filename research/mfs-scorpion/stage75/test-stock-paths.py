"""Two selected stock paths, compared against Lab72, no installed kernel needed."""
from pathlib import Path
import tempfile,sys,os,subprocess,hashlib
r=Path(__file__).resolve().parent
baseline,candidate,original=map(lambda s:Path(s).resolve(),sys.argv[1:])
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp);dummy=d/'dummy.bin';dummy.write_bytes(bytes(25600))
    # Valid synthetic 80-track TRD service sector; no writes.
    floppy=d/'synthetic.trd';raw=bytearray(655360);raw[2273:2281]=bytes([0,1,22,0,240,9,16,0]);raw[2293:2301]=b'TESTDISK';floppy.write_bytes(raw)
    for name,keys,fl in [('no-hdd','dde',False),('trdos-cat','dex',True)]:
        outputs=[]
        for label,p in [('baseline',baseline),('candidate',candidate)]:
            sub=d/name/label;sub.mkdir(parents=True)
            rom=sub/'rom64.bin';rom.write_bytes(p.read_bytes()[:65536])
            env={**os.environ,'BASE_ROM':str(original),'EXPECTED_KERNEL':str(dummy),'MGR_PAYLOAD':str(r/'manager/copy.bin'),'GUARD':'1','CHECK_REGION':'1'}
            if fl:env['FLOPPY']=str(floppy)
            q=subprocess.run([r/'preserve-run',rom,'15','0','none',keys],env=env,cwd=sub,capture_output=True,timeout=180)
            assert q.returncode==0,(name,label,q.stdout[-1000:],q.stderr[-1000:])
            assert b'ATA_WRITES=0' in q.stdout
            final='cat.ppm' if fl else 'key03-e.ppm';outputs.append((sub/final).read_bytes())
        assert outputs[0]==outputs[1],name
        print(name,'PASS final screen identical, no ATA writes, patched-region read guard',flush=True)
    assert floppy.read_bytes()==raw
