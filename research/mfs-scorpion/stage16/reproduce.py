"""Reproduce Lab16 on fresh independent HDI clones. Requires previous Lab14 build."""
from pathlib import Path
import os,subprocess,hashlib
from PIL import Image
r=Path(__file__).resolve().parent
base=r/'../stage14/reproduced/disk02.hdi'
rom=r/'../stage11/target.rom'
original=r/'../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN'
prof=r/'reference/ProfRomZS256_v4n.rom'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for p,h in [(base,'beded5a7844d16afce418a45f440f2eef36a60c6a4711e2028a3c91fbb132e7e'),(rom,'5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93'),(original,'96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97'),(prof,'307e1099f34a8ad32bb21dc396d03070e7f2b4b67dbb7c9d24b91801992c6d45')]:
 assert sha(p)==h,(p,h)
def clone(src,dst):
 assert not dst.exists() and not dst.is_symlink(),dst
 subprocess.run(['cp','--sparse=always',str(src),str(dst)],check=True)
# use a clean environment for every subprocess
def run(args,extra,cwd,log,err=None):
 env={k:v for k,v in os.environ.items() if not k.startswith(('CROC_','SCORP_','ROM_','LAB14_','LAB16_','FAIL_','FDD_'))}
 env.update(extra)
 with log.open('wb') as f:
  if err:
   with err.open('wb') as e:subprocess.run(list(map(str,args)),env=env,cwd=cwd,stdout=f,stderr=e,check=True,timeout=300)
  else:subprocess.run(list(map(str,args)),env=env,cwd=cwd,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=300)
def ref(src,kind,name,key_file):
 dst=r/kind/(name+'.hdi');folder=r/kind/name;folder.mkdir(parents=True,exist_ok=True)
 clone(src,dst)
 run([r/'reference-run','scorp-keys',prof,'0','3000000',folder/'current.ppm',dst,'0',(r/'reference'/key_file).read_text().strip()],{'LAB16_REFERENCE':'YES','SCORP_NEMO':'1'},r,folder/'run.log',folder/'ata.log')
 im=Image.open(folder/'current.ppm');im.resize((768,576),Image.Resampling.NEAREST).save(folder/'current.png')
 return dst
def native(src,name,typ,count,size,nm,schedule):
 dst=r/'native'/(name+'.hdi');clone(src,dst)
 run([r/'copy-run',original,rom,dst,r/'probe.bin',typ,count,size,nm,1,*schedule],{'LAB16_WRITE':'YES'},r,r/'native'/(name+'.log'))
 assert 'status=a5' in (r/'native'/(name+'.log')).read_text()
 return dst
refc=ref(base,'reference','collection','collection.keys')
refi=ref(refc,'reference','isdos','isdos.keys')
natc=native(base,'collection',1,2,0,'lab16',[35844,35845,32])
nati=native(natc,'isdos',3,0,1024,'test16',[32])
ref(refc,'reference','list','list.keys')
ref(natc,'native','list','list.keys')
lab14=(r/'../stage14').resolve()
for k,src in [('native',nati),('reference',refi)]:
 dst=lab14/f'lab16-{k}-newdisk.hdi';clone(src,dst)
 run([lab14/'copy-run',original,lab14/'experimental.rom',dst,lab14/'source.trd',lab14/'probe.bin',3,0,1280],{'LAB14_WRITE':'YES','BOUND_LO':'35847'},lab14,r/k/'newdisk-copy.log')
d=r/'native/cold-boot';d.mkdir(exist_ok=True)
run([r/'../stage12/menu-run',rom,15,0,nati,'dde'],{'BASE_ROM':str(original),'EXPECTED_KERNEL':str(r/'../stage8/images/saved-kernel.bin'),'MGR_PAYLOAD':str(r/'../stage12/probe.bin'),'GUARD':'1','VERIFY':'1'},d,d/'run.log')
subprocess.run(['python3',str(r/'verify-evidence.py')],cwd=r,check=True)
