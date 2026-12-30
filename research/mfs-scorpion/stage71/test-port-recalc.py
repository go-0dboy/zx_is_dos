"""Run only the four matching fixtures through the unchanged Z80 manager."""
from pathlib import Path
import hashlib, json, os, re, subprocess, sys, tempfile
from recalc_fixtures import cases
r=Path(__file__).resolve().parent/'manager'
src=Path(sys.argv[1]).resolve()/'ref-init/blank.hdi'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(src)=='ad7dbba983a707ed164f0a846bbdd0fda274a295b2ff59ca908d40be20672abd'
results=[]
with tempfile.TemporaryDirectory(prefix='mfs-port71-') as tmp:
 for name,root,child,child2 in cases:
  d=Path(tmp)/name;d.mkdir();p=d/'clone.hdi'
  subprocess.run(['cp','--sparse=always',src,p],check=True)
  assert not p.is_symlink() and p.stat().st_nlink==1
  with p.open('r+b') as f:
   for lba,data in ((32,root),(1024,child),(4096,child2)):
    f.seek((lba+1)*512);f.write(data)
  before=sha(p)
  cmd=[str(r/'gap-run'),str(r/'creator.bin'),str(r/'base-common.bin'),str(p),'0','0','0','','1','0','0','0',str(r/'helper.bin'),'0','0',str(r/'shared.bin')]
  q=subprocess.run(cmd,cwd=d,env={**os.environ,'MFS_TEST_RECALC':'1','MFS_TRACE_READS':'1'},capture_output=True,text=True,timeout=30)
  reads=[int(x) for x in re.findall(r'READ LBA=(\d+)',q.stdout)]
  expected=[0,32,33]+([1024,1025] if name=='odd-child' else [])
  after=sha(p)
  assert q.returncode==0 and 'STATUS=e4' in q.stdout and 'writes=0 verified=0' in q.stdout and reads==expected and before==after,(name,q.stdout,q.stderr)
  results.append(dict(case=name,status='e4',reads=reads,writes=0,before_sha256=before,after_sha256=after))
  print(name,reads,'e4; 0 writes; full HDI identical',file=sys.stderr,flush=True)
  p.unlink()
assert sha(src)=='ad7dbba983a707ed164f0a846bbdd0fda274a295b2ff59ca908d40be20672abd'
print(json.dumps(dict(cases=results),indent=2))
