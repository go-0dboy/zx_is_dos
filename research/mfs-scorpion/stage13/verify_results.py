"""Offline cross-check of captured Lab13 data; optionally recompute full HDI hashes."""
import argparse, hashlib, json, re
from pathlib import Path
r=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument('--base',type=Path)
args=p.parse_args()
def sha(path):
    with path.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def load(path): return (r/path).read_text()
def seq(log): return [int(x) for x in re.findall(r'WRITE LBA=(\d+)',log)]
base_sha='826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137'
source_sha='8063fea5405be4c8dcdd3bcc0c0bacc3d2158f357e6a4350ddb621f503ef4a2c'
expected=['5edeb8a32e8d6c8e91ac723346730b46d0aed8050b8272725ecb755bfb179471','beded5a7844d16afce418a45f440f2eef36a60c6a4711e2028a3c91fbb132e7e']
assert sha(r/'probe.bin')=='93d2da64dabd59a038593217333039e2dcf922c799db61c6c1881f4c7c205ad4'
for path in ('source.trd','disk01-result.trd','disk02-result.trd'):
    assert (r/path).stat().st_size==655360 and sha(r/path)==source_sha
payload=(r/'source.trd').read_bytes()
result=json.loads(load('reproduced/results.json'))
for i,(lo,logname) in enumerate(((33283,'full-copy.log'),(34564,'full-copy2.log'))):
    name=f'disk0{i+1}'
    row=result[name]
    assert row==dict(before=base_sha if i==0 else expected[i-1],after=expected[i],payload=source_sha,verified_sectors=1280,range=[lo,lo+1280])
    for path in (logname,f'reproduced/{name}.log'):
        log=load(path)
        assert seq(log)==list(range(lo,lo+1280))
        assert 'status=a5 progress=160' in log
        assert 'VERIFIED_SECTORS=1280' in log and 'BIOS_CALLS=320 HOST_WATCHDOG=0' in log
        assert 'ATA READ=1286 IDENTIFY=1 WRITE=1280' in log and 'read=2560 write=0' in log
cases=json.loads(load('tests/results.json'))
assert len(cases)==22
assert sum(x['status'] in {'e2','e4','e6','ea','eb'} for x in cases.values())==15
for name,row in cases.items():
    log=load(f'tests/{name}/run.log')
    lo=int(row['injection'].get('BOUND_LO','33283'))
    assert seq(log)==list(range(lo,lo+row['writes']))
    if row['status']=='HOST_GUARD':
        assert 'BIOS touched protected code/state RAM 9fff' in log and 'ATA_WRITE=0' in log
    else:
        assert f"status={row['status']}" in log and f"VERIFIED_SECTORS={row['verified']} " in log
        assert f"WRITE={row['writes']} " in log and 'FDC commands=' in log and 'write=0' in log
    if row['committed']==0: assert row['before_sha256']==row['after_sha256']
log=load('cold-boot/run.log')
assert 'STAGE seen=1 diff=0' in log and 'ATA_WRITES=0' in log and 'ide+6 channel=9fff len=1629' in log
assert all(f'{dev} maps to 2' in log for dev in 'SQT')
assert 'rc=96' in load('gate.log')
print('PASS: fixture and probe hashes, 4 captured full runs, 22 cases, cold boot log, image gate')
if args.base:
    base=args.base.resolve()
    assert base.stat().st_size==256901632 and sha(base)==base_sha
    def digest(patches):
        h=hashlib.sha256()
        with base.open('rb') as f:
            for pos,data in sorted(patches):
                assert f.tell()<=pos
                while f.tell()<pos: h.update(f.read(min(1024*1024,pos-f.tell())))
                assert len(f.read(len(data)))==len(data)
                h.update(data)
            while chunk:=f.read(1024*1024): h.update(chunk)
        return h.hexdigest()
    a=((33283+1)*512,payload)
    b=((34564+1)*512,payload)
    assert digest([a])==expected[0] and digest([a,b])==expected[1]
    for row in cases.values():
        edits=[(pos,bytes.fromhex(data)) for pos,data in row['changes']]
        assert digest(edits)==row['before_sha256']
        if row['committed']:
            lo=int(row['injection'].get('BOUND_LO','33283'))
            edits.append(((lo+1)*512,payload[:row['committed']*512]))
        assert digest(edits)==row['after_sha256']
    print('PASS: exact HDI hashes reconstructed for both disks and all 22 cases')
