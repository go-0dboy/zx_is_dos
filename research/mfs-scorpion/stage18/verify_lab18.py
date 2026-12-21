"""Compare closed HDIs sector by sector and verify real iS-DOS file writes."""
from pathlib import Path
import hashlib,json,re
r=Path(__file__).resolve().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def diff(a,b):
 out=[]
 with a.open('rb') as x,b.open('rb') as y:
  l=-1
  while True:
   u=x.read(1024*1024);v=y.read(1024*1024);assert len(u)==len(v)
   if not u:break
   if u!=v:out.extend(l+i//512 for i in range(0,len(u),512) if u[i:i+512]!=v[i:i+512])
   l+=len(u)//512
 return out
def part(p,start):
 with p.open('rb') as f:f.seek((start+1)*512);return f.read(1048576)
def getfile(v,name):
 for i in range(768,1792,32):
  d=v[i:i+32]
  if d[:11]==name:
   s=int.from_bytes(d[17:19],'little');n=int.from_bytes(d[14:17],'little')
   p=v[s*256:s*256+n];assert len(p)==n and (-sum(p)&65535)==int.from_bytes(d[26:28],'little')
   return d,p
 raise ValueError(name)
base=r/'../stage17/readback-test.hdi'
rom=r/'../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN';target=r/'../stage11/target.rom'
for p,h in [(rom,'96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97'),(target,'5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93'),(base,'fbceb316a4a8dcbf4e84e4cb1bff7e465d9488083bdb3410d05c5a01a611b4cc')]:assert sha(p)==h
res={'sha256':{p.name:sha(p) for p in (base,rom,target)},'diff':{},'files':{},'traces':{},'assertions':[]}
ev=r/'evidence';ev.mkdir(exist_ok=True)
for f in ['normal-final.hdi','maintenance-native.hdi','kernel-normal.hdi']:
 assert sha(r/f)==sha(base),f
 res['assertions'].append(f+' exact base after tests')
assert sha(r/'interrupted-normal.hdi')==sha(r/'../stage17/interrupted.hdi')
seeded=r/'unaligned-ready.hdi'
assert part(seeded,38408)==part(base,40960)
assert all(38408<=i<40456 for i in diff(base,seeded))
res['assertions'].append('native seeded image matches reconstructed fixture')
for a,b,log,cnt in [(base,r/'unaligned-format.hdi','unaligned-format.log',46),(r/'unaligned-format.hdi',r/'trace-format.hdi','trace-format.log',46),(r/'unaligned-format.hdi',r/'actual-file.hdi','actual-file.log',6),(r/'actual-file.hdi',r/'actual-readback.hdi','actual-readback.log',6),(seeded,r/'seeded-copy.hdi','seeded-copy.log',6)]:
 v=part(b,38408);delta=diff(a,b);assert all(38408<=i<40456 for i in delta)
 txt=(r/log).read_text();writes=[(int(x),int(n)) for x,n in re.findall(r'ATA WRITE lba=(\d+) n=(\d+)',txt)]
 assert len(writes)==cnt and all(38408<=l<40456 and n==1 for l,n in writes)
 assert set(delta)<={l for l,n in writes};res['diff'][b.name]=delta
 res['traces'][log]={'writes':len(writes),'distinct_written':len({l for l,n in writes}),'changed_sectors':len(delta)}
 if 'format' in b.name:
  assert v==(r/'../stage17/evidence/format-test2.raw').read_bytes()
  assert 'WRITE=46 READ=6244' in txt
  assert 'STATE=2' in txt
 else:
  lines=[ln for ln in txt.splitlines() if ln.startswith('COMMAND ')]
  assert len(lines)==(3 if b.name=='actual-readback.hdi' else 5)
  assert all('PC=7001' in x and 'SP=f8bd/f8bd' in x and 'F=44' in x for x in lines)
  for nm in ([b'readme  txt'] if b.name=='actual-file.hdi' else [b'readme  txt',b'verify  txt'] if b.name=='actual-readback.hdi' else [b'readme  txt',b'verify  txt',b'new     txt']):
   d,p=getfile(v,nm);assert len(p)==823 and hashlib.sha256(p).hexdigest()=='2d93ab9b8d540554168e5d40d07659104b6b2549a4fefe218476bda7ac9fc21d'
   res['files'][b.name+':'+nm.decode()]={'length':len(p),'sha256':hashlib.sha256(p).hexdigest(),'descriptor':d.hex()}
 res['sha256'][b.name]=sha(b)
 if b.name in ['unaligned-format.hdi','actual-readback.hdi']: (ev/(b.stem+'.raw')).write_bytes(v)
for f,status,skip,c,d,e in [('actual-readback','a5',0,1024,38408,40960),('interrupted-normal','a5',2,1024,0,0),('bad-crc','e4',0,0,0,0),('bad-overlap','e4',0,0,0,0)]:
 txt=(r/f'api-{f}.log').read_text()
 assert f'status={status} SKIPPED={skip}' in txt and ' WRITE=0' in txt
 assert all(f'MAP {dev} LBA={lba} ' in txt for dev,lba in zip('CDE',(c,d,e)))
res['assertions'].append('4 read-only manager API tests passed')
cold=(r/'cold-boot/run.log').read_text()
assert 'STAGE seen=1 diff=0' in cold and 'ATA_WRITES=0' in cold and all(f'{x} maps to 2' in cold for x in 'SQT')
assert 'ide+6 channel=9fff len=1629' in cold
res['assertions'].append('original HDD boot kernel exact, no ATA writes; DEV completion unproven')
for f in ['boot-install.hdi','boot-install-trace.hdi']:
 assert sha(r/f)==sha(r/'actual-readback.hdi')
res['assertions'].append('SV failed without any disk delta')
for f in ['mfs-lba.blk','mfs-lba-maint.blk','normal.DSK','maint.DSK','manager.bin']:
 res['sha256'][f]=sha(r/f)
(ev/'lab18-results.json').write_text(json.dumps(res,indent=2))
print(json.dumps(res,indent=2))
