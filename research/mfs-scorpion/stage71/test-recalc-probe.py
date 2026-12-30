"""Four new Recalc probes on independent copies of the existing ProfROM fixture."""
from pathlib import Path
import concurrent.futures,hashlib,json,os,re,struct,subprocess,sys,tempfile
r=Path(sys.argv[1]).resolve();rom=r/'private/ProfRomZS256_v4n.rom';src=r/'ref-init/blank.hdi'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(rom)=='307e1099f34a8ad32bb21dc396d03070e7f2b4b67dbb7c9d24b91801992c6d45'
assert sha(src)=='ad7dbba983a707ed164f0a846bbdd0fda274a295b2ff59ca908d40be20672abd'
exe=Path(__file__).resolve().parent/'private/reference-recalc'
from recalc_fixtures import cases
keys='E.~.h,p,E,v,E,.,v,v,v,E,.,y,E,.'
with tempfile.TemporaryDirectory(prefix='mfs-recalc71-') as tmp:
 def run(item):
  name,root,child,child2=item;d=Path(tmp)/name;d.mkdir();p=d/'clone.hdi'
  subprocess.run(['cp','--sparse=always',src,p],check=True)
  assert p.is_file() and not p.is_symlink() and p.stat().st_nlink==1
  with p.open('r+b') as f:
   for lba,data in ((32,root),(1024,child),(4096,child2)):
    f.seek((lba+1)*512);f.write(data)
  before=sha(p);orig=d/'before.hdi';subprocess.run(['cp','--sparse=always',p,orig],check=True)
  with (d/'run.log').open('w') as o,(d/'ata.log').open('w') as e:
   q=subprocess.run([str(exe),'scorp-keys',str(rom),'0','3000000','screen.ppm',str(p),'0',keys],cwd=d,env={**os.environ,'SC25_MENU':'1','SCORP_NEMO':'1'},stdout=o,stderr=e,timeout=180)
  assert q.returncode in (0,86),(name,q.returncode)
  events=[dict(op=op,lba=int(a),count=int(b),phase=int(c),pc=pc) for op,a,b,c,pc in re.findall(r'SC25 ATA (READ|WRITE) lba=(\d+) count=(\d+) phase=(\d+) PC=([0-9a-f]+)',(d/'ata.log').read_text())]
  assert events
  after=sha(p);changes=[]
  with orig.open('rb') as a,p.open('rb') as b:
   off=0
   while (x:=a.read(1048576)):
    y=b.read(len(x));assert len(y)==len(x)
    if x!=y:
     for i in range(0,len(x),512):
      u,v=x[i:i+512],y[i:i+512]
      if u!=v:changes.append(dict(lba=(off+i)//512-1,offsets=[j for j in range(512) if u[j]!=v[j]],before=u.hex(),after=v.hex()))
    off+=len(x)
   assert not b.read(1)
  assert (not changes)==(before==after)
  cov=(d/'coverage-27.bin').read_bytes() if (d/'coverage-27.bin').exists() else b''
  if cov:assert len(cov)==33*16384
  result=dict(case=name,exit=q.returncode,full_hdi_identical=before==after,changes=changes,phase26=[x for x in events if x['phase']==26],writes=[x for x in events if x['op']=='WRITE'],phase26_rom_fetch_addresses=[sum(cov[i*16384:(i+1)*16384]) for i in range(16)] if cov else None,before_sha256=before,after_sha256=after)
  print(name,q.returncode,'reads',[e['lba'] for e in result['phase26'] if e['op']=='READ'],'writes',[e['lba'] for e in result['phase26'] if e['op']=='WRITE'],'changed',[x['lba'] for x in changes],file=sys.stderr,flush=True)
  return result
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(run,cases))
assert sha(src)=='ad7dbba983a707ed164f0a846bbdd0fda274a295b2ff59ca908d40be20672abd'
print(json.dumps(dict(cases=results),indent=2))
