from pathlib import Path
from PIL import Image,ImageChops
import hashlib,json,re
r=Path(__file__).resolve().parent
def read(p):return (r/p).read_bytes()
def sha(p):return hashlib.sha256(read(p)).hexdigest()
def screen(a,b,region=None):
 x,y=[Image.open(r/p) for p in (a,b)]
 if region:x,y=x.crop(region),y.crop(region)
 assert ImageChops.difference(x,y).getbbox() is None,(a,b,region)
def watch(log,n,size):
 assert log.count(f'LOADED_BYTES {size} diff=0')==n
 assert len(re.findall(r'AT_EXIT BANK2_RAM_DIFF=0 SCREEN_DIFF=\d+ NON_SCREEN_DIFF=0',log))==n
 assert log.count('WRITE_WATCH outside=0')==n
 assert all(int(x,16)>=0x5700 for x in re.findall(r'min_sp=([0-9a-f]{4})',log))
 assert f'HOOK_TRACE hook={n} loader=1 ram=1 returned={n}' in log
assert sha('probe.bin')=='ab92b874a117804822d49ad325c5517f7304bcf98197b8cb8a3f68a3616a9a4a'
assert len(read('probe.bin'))==1513
assert sha('capacity/probe.bin')=='f610a4163f473ae91217347376e4ed9ae69115b04402616d18c692e346f6364f'
assert len(read('capacity/probe.bin'))==2333
cases=json.loads(read('tests/results.json'))
assert len(cases['cases'])==14 and len(cases['comparisons'])==9
invocations=0
for name,case in cases['cases'].items():
 log=read('tests/'+name+'/run.log').decode()
 assert case['last'] in log and 'ATA_WRITES=0' in log
 for cmd,n in case['ata'].items():assert len(re.findall('OUT [0-9a-f]{2}f0 '+cmd+' ',log))==n
 if name in ['browse_boot','cold_base','cold_patch']:
  assert 'STAGE seen=1 diff=0' in log and all(f'{x} maps to 2' in log for x in 'SQT')
 if name in ('browse_boot','bad_mbr','no_disk','trdos_after','basic_after','last_slot','bad_child','repeat'):
  n=2 if name=='repeat' else 1;watch(log,n,1513);invocations+=n
for case in cases['comparisons']:screen('tests/'+case['a'],'tests/'+case['b'],case['region'])
for name,mark in [('bad_mbr','e2'),('no_disk','e1'),('bad_child','e6')]:assert b'MARKER '+mark.encode() in read('tests/'+name+'/run.log')
data=json.loads(read('extended-tests/results.json'));assert len(data)==3
for name,case in data.items():
 log=read('extended-tests/'+name+'/run.log').decode();watch(log,1,1513);invocations+=1
 assert 'ATA_WRITES=0' in log and 'LOADER PC=3cad' in log
 if name=='browse_boot':assert 'STAGE seen=1 diff=0' in log and all(f'{x} maps to 2' in log for x in 'SQT')
 screen('extended-tests/'+name+'/'+case['screen'],'tests/'+case['baseline'])
log=read('capacity/run.log').decode();watch(log,1,2333);invocations+=1
assert 'ATA_WRITES=0' in log and 'LOADER PC=3cad' in log
screen('capacity/key05-3.png','tests/browse_boot/key05-3.png')
screen('tests/last_slot/key05-p.png','tests/last_slot/key06-4.png')
assert invocations==13
print('18 case logs, 13 guarded manager invocations, 14 screen comparisons verified.')
