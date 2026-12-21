"""Full image comparisons, recorded I/O, and original filesystem payload checks."""
from pathlib import Path
import hashlib,json,re
r=Path(__file__).resolve().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def diff(a,b):
 d=[]
 with a.open('rb') as x,b.open('rb') as y:
  l=-1
  while True:
   u=x.read(512*1024);v=y.read(512*1024);assert len(u)==len(v)
   if not u:break
   if u!=v:d.extend(l+i//512 for i in range(0,len(u),512) if u[i:i+512]!=v[i:i+512])
   l+=len(u)//512
 return d
def part(p):
 with p.open('rb') as f:f.seek((40960+1)*512);return f.read(1048576)
def getfile(v,name):
 for i in range(768,1792,32):
  d=v[i:i+32]
  if d[:11]==name:
   s=int.from_bytes(d[17:19],'little');n=int.from_bytes(d[14:17],'little')
   p=v[s*256:s*256+n];assert len(p)==n and (-sum(p)&65535)==int.from_bytes(d[26:28],'little')
   return d,p
 raise ValueError(name)
base=r/'../stage16/native/isdos.hdi';aligned=r/'aligned.hdi';fmt=r/'format-test2.hdi';files=r/'file-test.hdi';readback=r/'readback-test.hdi'
for p,h in [(r/'../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN','96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97'),(r/'../stage11/target.rom','5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93'),(base,'5c71350c6c48673b2422fd7c1c3abeaa6e1e0328d2a752562a3265f7209dd87a'),(aligned,'96971339fd7307a6459259ce5a94411b844c773fdcebdedf434fd8387e0ca4a7'),(fmt,'856ee397ba56b84f20d7441d5fd4ed5dcdb483051e2cfbac8c60fec3de888193'),(files,'fcb3f5aa1627536671d1a52441646dd72d56c09b0ad6e7cc6e063a78780fbbb3'),(readback,'fbceb316a4a8dcbf4e84e4cb1bff7e465d9488083bdb3410d05c5a01a611b4cc')]:
 assert sha(p)==h,(p,sha(p))
assert diff(base,aligned)==[32]
assert part(aligned)==bytes(1048576)
v=part(fmt)
assert v[2:13]==b'ABILITY DSK' and v[13:16]==b'DSK' and int.from_bytes(v[18:20],'little')==4096
assert v[256]==0xfe and not any(v[257:768])
assert v[0x300:0x30b]==b'\xff.         ' and v[0x320:0x32b]==b'device  sys'
assert diff(aligned,fmt)==[40960,40961]
b=(r/'installer.DSK').read_bytes();assert hashlib.sha256(b).hexdigest()=='69f1f92268c67cec770e67de9609e293198913f64d8a184c67f6e0448b261f16'
q=b''.join(b[i+256:i+5376] for i in range(256,len(b),5376));d=q[0x4a0:0x4c0];assert d[:11]==b'readme  txt'
s=int.from_bytes(d[17:19],'little');n=int.from_bytes(d[14:17],'little');source=q[s*256:s*256+n]
assert len(source)==823
e=r/'evidence';e.mkdir(exist_ok=True)
result={'sha256':{p.name:sha(p) for p in (base,aligned,fmt,files,readback)},'diff':{},'files':{},'traces':{}}
for original,new,log in [(aligned,fmt,'interactive2.log'),(fmt,files,'file-test.log'),(files,readback,'readback-test.log')]:
 delta=diff(original,new);assert all(40960<=l<43008 for l in delta)
 txt=(r/log).read_text()
 writes=[(int(a),int(n)) for a,n in re.findall(r'ATA WRITE lba=(\d+) n=(\d+)',txt)]
 assert writes and all(40960<=a and a+n<=43008 for a,n in writes)
 touched={a+i for a,n in writes for i in range(n)}
 assert set(delta)<=touched
 result['diff'][new.name]=delta
 result['traces'][log]={'write_cmds':len(writes),'sector_transfers':sum(n for a,n in writes),'distinct_written':len(touched),'read_cmds_target':len(re.findall('ATA READ target',txt))}
 if new==fmt:
  reads=[(int(a),int(n)) for a,n in re.findall(r'ATA READ target lba=(\d+) n=(\d+)',txt)]
  assert [(a,n) for a,n in reads if n==32]==[(a,32) for a in range(40960,43008,32)]
  assert 'END PC=b05c WRITE=14 READ=112' in txt
 else:
  lines=[ln for ln in txt.splitlines() if ln.startswith('COMMAND ')]
  assert len(lines)==3 and all('PC=7001' in x and re.search(r'F=44\b',x) for x in lines)
 for nm in ([b'readme  txt'] if new==files else [b'readme  txt',b'verify  txt'] if new==readback else []):
  desc,p=getfile(part(new),nm);assert p==source
  result['files'][new.name+':'+nm.decode()]={'length':len(p),'sha256':hashlib.sha256(p).hexdigest(),'descriptor':desc.hex()}
 (e/(new.stem+'.raw')).write_bytes(part(new))
cold=(r/'cold-boot/run.log').read_text()
assert 'STAGE seen=1 diff=0' in cold and 'ATA_WRITES=0' in cold and all(f'{x} maps to 2' in cold for x in 'SQT')
assert 'ide+6 channel=9fff len=1629' in cold
result['cold_boot']={'kernel_diff':0,'length':25600,'ATA_WRITES':0,'DEV_completed':False}
(e/'lab17-results.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
