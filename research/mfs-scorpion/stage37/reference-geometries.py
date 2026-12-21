"""Reproduce Scorpion container creation on new, private, zero-filled HDI files only."""
from pathlib import Path
import concurrent.futures, os, struct, subprocess, hashlib, re, json
r=Path(__file__).resolve().parent
reference=r.parent/'stage36/reference'
rom=r.parent/'stage25/private/ProfRomZS256_v4n.rom'
assert hashlib.sha256(rom.read_bytes()).hexdigest()=='307e1099f34a8ad32bb21dc396d03070e7f2b4b67dbb7c9d24b91801992c6d45'
keyseq='E.~.h,p,E,v,E,v,E,y,E'
cases=[(256,16,32),(1024,16,32),(1960,8,32),(980,16,63),(64,16,32)]
def run(geo):
 c,h,s=geo; cap=c*h*s
 d=r/f'private/ref-{c}-{h}-{s}';d.mkdir(parents=True,exist_ok=False)
 p=d/'blank.hdi'
 with p.open('xb') as f:
  f.write(struct.pack('<8I',0,0,512,cap*512,512,s,h,c));f.truncate(512+cap*512)
 with (d/'run.log').open('wb') as o,(d/'ata.log').open('wb') as e:
  q=subprocess.run([str(reference),'scorp-keys',str(rom),'0','3000000','screen.ppm',str(p),'0',keyseq],cwd=d,env={**os.environ,'SC25_MENU':'1','SCORP_NEMO':'1'},stdout=o,stderr=e,timeout=90)
 writes=[(int(lba),int(n),int(phase)) for lba,n,phase in re.findall(r'^SC25 ATA WRITE lba=(\d+) count=(\d+) phase=(\d+)$',(d/'ata.log').read_text(),re.M)]
 with p.open('rb') as f:
  f.seek(512);m=f.read(512); entry=m[446:462]; changed=[]
  f.seek(512);lba=0
  while data:=f.read(1024*1024):
   if data.strip(b'\0'):
    changed.extend(lba+i//512 for i in range(0,len(data),512) if data[i:i+512].strip(b'\0'))
   lba+=len(data)//512
 start,n=struct.unpack_from('<II',entry,8)
 return {'geometry':geo,'capacity':cap,'exit':q.returncode,'mbr_signature':m[510:].hex(),'entry':entry.hex(),'type':entry[4],'start':start,'length':n,'tail':cap-start-n if n else None,'startup_writes':sorted({a for a,n,t in writes if t==0}),'user_writes':[a for a,n,t in writes if t!=0],'changed_lbas':changed}
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex: results=list(ex.map(run,cases))
(r/'geometries.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(results,indent=2))
