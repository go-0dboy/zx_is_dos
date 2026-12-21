"""Offline cross-checks of Lab14 captured forward copies and fault tests."""
from pathlib import Path
import argparse,hashlib,re,json
r=Path(__file__).resolve().parent
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):return (r/p).read_text()
def seq(s):return [int(x) for x in re.findall(r'WRITE LBA=(\d+)',s)]
def parse(s,k):return int(re.search(k+r'=(\d+)',s)[1])
source_sha='8063fea5405be4c8dcdd3bcc0c0bacc3d2158f357e6a4350ddb621f503ef4a2c'
base_sha='826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137'
hdi_sha=['5edeb8a32e8d6c8e91ac723346730b46d0aed8050b8272725ecb755bfb179471','beded5a7844d16afce418a45f440f2eef36a60c6a4711e2028a3c91fbb132e7e']
assert sha(r/'probe.bin')=='553050479f37a13420ceef2516588c8de6c9e7b8e67ef14efede26f35d16888e'
assert sha(r/'fdd-rom.bin')=='7df0f59fb2c02f15f057dab09a8fca728293908576d33822ccc508b8284b6755'
for p in ('source.trd','reproduced/disk01-result.trd','reproduced/disk02-result.trd'):
 assert (r/p).stat().st_size==655360 and sha(r/p)==source_sha
result=json.loads(load('reproduced/results.json'))
for i,lo in enumerate((33283,34564)):
 name=f'disk0{i+1}'
 assert result[name]==dict(before=hdi_sha[i-1] if i else base_sha,after=hdi_sha[i],payload=source_sha,verified_sectors=1280,range=[lo,lo+1280])
 paths=[f'reproduced/{name}.log']+(['trial.log'] if i==0 else [])
 for p in paths:
  s=load(p)
  assert seq(s)==list(range(lo,lo+1280)) and 'status=a5 progress=160' in s
  for x in ('VERIFIED_SECTORS=1280','DIRECT_CALLS=160','DATA_BYTES=655360 FORCE=0 FDD_REASON=00','ATA READ=1286 IDENTIFY=1 WRITE=1280','read=2560 write=0','DIRECT_RAM_RANGES a000-afff bfea-bfed','SYSTEM_RAM_DIFF=0','BIOS_CALLS=0 HOST_WATCHDOG=0'):
   assert x in s,(p,x)
faults=json.loads(load('faults/results.json'))
expected=dict(missing_disk=2,signals_missing=1,early_irq=3,data_signals_missing=1,end_irq_missing=1,extra_drq=4,busy_stuck=6,crc_first=2,crc_track1=2,actual_128_byte=3,actual_512_byte=4,missing_sector=3)
assert set(faults)==set(expected)
for name,reason in expected.items():
 row=faults[name];s=load(f'faults/{name}.log');committed=8 if name=='crc_track1' else 0
 assert row['reason']==reason and row['committed']==committed and row['before']==base_sha and row['forced']==1
 assert f'FDD_REASON={reason:02x}' in s and 'status=e7' in s and 'SYSTEM_RAM_DIFF=0' in s
 assert parse(s,'MAX_CALL_STEPS')==row['max_steps'] and 'BIOS_CALLS=0 HOST_WATCHDOG=0' in s and 'write=0' in s
 assert seq(s)==list(range(33283,33283+committed)) and parse(s,'VERIFIED_SECTORS')==committed
 if not committed:assert row['after']==base_sha
s=load('cold-boot/run.log');assert 'STAGE seen=1 diff=0' in s and 'ATA_WRITES=0' in s
assert all(f'{dev} maps to 2' in s for dev in 'SQT')
assert 'ide+6 channel=9fff len=1629' in s
print('PASS: 3 full copies, 12 faults, ROM driver/probe hashes, cold boot')
p=argparse.ArgumentParser();p.add_argument('--base',type=Path);args=p.parse_args()
if args.base:
 base=args.base.resolve();assert sha(base)==base_sha
 payload=(r/'source.trd').read_bytes()
 def overlay(patches):
  h=hashlib.sha256()
  with base.open('rb') as f:
   for lo,d in patches:
    pos=(lo+1)*512
    assert f.tell()<=pos
    while f.tell()<pos:h.update(f.read(min(pos-f.tell(),1024*1024)))
    assert len(f.read(len(d)))==len(d);h.update(d)
   while chunk:=f.read(1024*1024):h.update(chunk)
  return h.hexdigest()
 assert overlay([(33283,payload)])==hdi_sha[0]
 assert overlay([(33283,payload),(34564,payload)])==hdi_sha[1]
 assert overlay([(33283,payload[:4096])])==faults['crc_track1']['after']
 print('PASS: exact HDI hashes reconstructed for both copies and CRC partial-write case')
