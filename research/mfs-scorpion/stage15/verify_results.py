"""Cross-check captured reverse-copy results and negative cases without real hardware."""
from pathlib import Path
import hashlib,re,json
r=Path(__file__).resolve().parent
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p): return (r/p).read_text()
payload_sha='8063fea5405be4c8dcdd3bcc0c0bacc3d2158f357e6a4350ddb621f503ef4a2c'
blank_sha='27525988ce1e5996c113c52eae127b806bedf0ec3c08d8a605c48889298d3a50'
assert sha(r/'probe.bin')=='b190801cf7c461b9c658b818401672b5e0b0a24d9a6b5b0c3e8a37635f33bb75'
assert sha(r/'fdd-rom.bin')=='231ec9df617423875f8b179a36d5c0d0f8924450829c0ee76957fe7861aff47b'
assert sha(r/'blank.trd')==blank_sha
for file,lo in [('trial',33283),('disk02',34564)]:
 assert (r/f'{file}.trd').stat().st_size==655360
 assert sha(r/f'{file}.trd')==payload_sha
 s=load(f'{file}.log')
 for x in ('status=a5 progress=160',f'VERIFIED_SECTORS=1280 RANGE={lo}..{lo+1280}','DIRECT_CALLS=480','DATA_BYTES=1310720 FORCE=0 FDD_REASON=00','ATA READ=1286 IDENTIFY=1 WRITE=0','read=5120 write=2560','SYSTEM_RAM_DIFF=0','DIRECT_RAM_RANGES bfea-bfed c000-cfff','BIOS_CALLS=0 HOST_WATCHDOG=0','SAVED CLONED TRD'):
  assert x in s,(file,x)
 if file=='disk02':assert [int(x) for x in re.findall(r'READ DATA LBA=(\d+)',s)]==list(range(lo,lo+1280))
faults=json.loads(load('faults/results.json'))
cases={
 'preflight':('a6',0,0,0),
 'write_protect':('e8',7,0,0),
 'missing_destination':('e7',2,0,0),
 'bad_source_geometry':('e7',0,0,0),
 'destination_crc':('e7',2,0,0),
 'short_sector':('e7',3,0,0),
 'next_track_timeout':('e7',1,16,8),
 'verify_mismatch':('e9',0,16,0),
}
assert set(faults)==set(cases)
payload=(r/'trial.trd').read_bytes();blank=(r/'blank.trd').read_bytes()
for name,(status,reason,writes,verified) in cases.items():
 row=faults[name];s=load(f'faults/{name}.log')
 assert (row['status'],row['reason'],row['fdc_writes'],row['verified_hdd_sectors'])==(status,reason,writes,verified)
 assert f'status={status}' in s and f'FDD_REASON={reason:02x}' in s and f'write={writes}\n' in s
 assert f'VERIFIED_SECTORS={verified} ' in s and 'SYSTEM_RAM_DIFF=0' in s and 'HOST_WATCHDOG=0' in s
 assert re.search(r'ATA READ=\d+ IDENTIFY=1 WRITE=0 ',s)
 assert row['hdd_before']==row['hdd_after']
 n=4096 if writes else 0
 assert row['modified_bytes']==n and row['floppy_after']==hashlib.sha256(payload[:n]+blank[n:]).hexdigest()
 if writes: assert 'SAVED CLONED TRD' in s
assert 'rc=96' in load('gate.log')
s=load('cold-boot/run.log');assert 'STAGE seen=1 diff=0' in s and 'ATA_WRITES=0' in s
assert all(f'{dev} maps to 2' in s for dev in 'SQT')
assert 'ide+6 channel=9fff len=1629' in s
print('PASS: 2 reverse copies (Disk02 traced LBA), 8 negative cases, image gate, cold boot')
