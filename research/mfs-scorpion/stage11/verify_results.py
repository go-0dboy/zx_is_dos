from pathlib import Path
import hashlib,json,re
from PIL import Image,ImageChops
r=Path(__file__).resolve().parent
def get(path): return (r/path).read_bytes()
def sha(p):return hashlib.sha256(get(p)).hexdigest()
assert sha('probe.bin')=='89b69d4dcae5a16d31b367622b2a505372129b31201e437989802f96bc90e3b9'
assert len(get('probe.bin'))==1633
data=json.loads(get('tests/results.json'))
assert len(data['cases'])==11 and len(data['comparisons'])==9
for name,case in data['cases'].items():
 log=get('tests/'+name+'/run.log').decode()
 assert 'ATA_WRITES=0' in log
 assert case['last'] in log
 for cmd,n in case['ata'].items():
  assert len(re.findall('OUT [0-9a-f]{2}f0 '+cmd+' ',log))==n
 if name in ('browse_boot','cold_base','cold_patch'):
  assert 'STAGE seen=1 diff=0' in log and 'len=1629' in log and all(f'{x} maps to 2' in log for x in 'SQT')
 if name in ('browse_boot','bad_mbr','no_disk','trdos_after','basic_after'):
  assert 'LOADED_BYTES 1633 diff=0' in log and 'HOOK_TRACE hook=1 loader=1 ram=1 returned=1' in log
assert b'BANK2_RAM_DIFF=1713' in get('tests/browse_boot/run.log')
assert b'MARKER e1' in get('tests/no_disk/run.log')
assert b'MARKER e2' in get('tests/bad_mbr/run.log')
for comp in data['comparisons']:
 x,y=[Image.open(r/'tests'/comp[k]) for k in ('a','b')]
 if comp['region']:x,y=x.crop(comp['region']),y.crop(comp['region'])
 assert ImageChops.difference(x,y).getbbox() is None
print('Verified archived payload, 11 case logs and nine screen comparisons.')
