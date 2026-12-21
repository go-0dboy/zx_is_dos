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
   u=x.read(1048576);v=y.read(1048576);assert len(u)==len(v)
   if not u:break
   if u!=v:out.extend(l+i//512 for i in range(0,len(u),512) if u[i:i+512]!=v[i:i+512])
   l+=len(u)//512
 return out
def getfile(p,name):
 with p.open('rb') as f:f.seek(2308*512);v=f.read(262144)
 assert v[13:16]==b'DSK' and int.from_bytes(v[18:20],'little')==1024 and int.from_bytes(v[20:22],'little')==2
 for i in range(512,1536,32):
  d=v[i:i+32]
  if d[:11]==name:
   n=int.from_bytes(d[14:17],'little');s=int.from_bytes(d[17:19],'little');p=v[s*256:s*256+n]
   assert len(p)==823 and (-sum(p)&65535)==int.from_bytes(d[26:28],'little')
   h=hashlib.sha256(p).hexdigest();assert h=='2d93ab9b8d540554168e5d40d07659104b6b2549a4fefe218476bda7ac9fc21d'
   return h
 raise AssertionError(name)
inputs=[r.parent/'stage14/lab39-clone.hdi',r/'format-results/format.hdi',r/'file-results/file.hdi',r/'readback-results/readback.hdi']
logs=[r/'format-results/format.log',r/'file-results/file.log',r/'readback-results/readback.log']
res=[]
for a,b,log,expected in zip(inputs,inputs[1:],logs,[45,6,6]):
 text=log.read_text();trace=[(int(l),int(n)) for l,n in re.findall(r'ATA WRITE lba=(\d+) n=(\d+)',text)]
 changed=diff(a,b);assert trace and len(trace)==expected and all(2307<=l<2819 and n==1 for l,n in trace)
 assert changed and set(changed)<={l for l,n in trace}
 assert 'SCAN=a5' in text
 if expected==6:
  assert len([line for line in text.splitlines() if line.startswith('COMMAND ') and 'F=44' in line and 'PC=7001' in line])==3
 res.append(dict(step=b.name,commands=len(trace),changed=changed,sha256=sha(b)))
assert getfile(inputs[2],b'readme  txt')==getfile(inputs[3],b'readme  txt')==getfile(inputs[3],b'verify  txt')
(r/'results.json').write_text(json.dumps(res,indent=2)+'\n')
print('PASS format, CAT/COPY, independent reboot, exact 823-byte readback; outside partition identical')
