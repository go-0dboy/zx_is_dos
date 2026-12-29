"""Profile actual cold-menu loading; pulse emulator NMI during idle manager."""
from pathlib import Path
import hashlib,os,subprocess,tempfile,re
r=Path(__file__).resolve().parent
base=Path(os.environ['LAB49_ROM512']).resolve()
boot=Path(os.environ['LAB57_BOOT_HDI']).resolve()
kernel=Path(os.environ['LAB57_KERNEL']).resolve()
roms=[('Lab57',Path(os.environ['LAB58_PREVIOUS512']).resolve()),('Lab58',Path(os.environ['MFS_ROM512']).resolve())]
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
original={p:sha(p) for p in (base,boot,kernel,*(p for _,p in roms))}
assert original[boot]=='826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137'
assert original[kernel]=='97eb0e1be53fda6c0a7cf51fb09ff07327e3957071e35fb74ec143fe176679ae'
with tempfile.TemporaryDirectory() as tmp:
 t=Path(tmp);stats=[]
 for name,p in roms:
  d=t/name;d.mkdir();rom=d/'64.rom';rom.write_bytes(p.read_bytes()[:65536])
  env={**os.environ,'BASE_ROM':str(base),'EXPECTED_KERNEL':str(kernel),'MGR_PAYLOAD':str(r/'manager/copy.bin'),'GUARD':'1','NATIVE_SEQUENCE':'1','VERIFY':'1'}
  if name=='Lab58':env['CHECK_REGION']='1'
  q=subprocess.run([r/'preserve-run',rom,'15','0',boot,'dddezqdde'],cwd=d,env=env,capture_output=True,text=True,timeout=180)
  assert q.returncode==0,(name,q.stdout[-3000:],q.stderr)
  for v in ('NMI seen=1','NATIVE manager return','STAGE seen=1 diff=0','ATA_WRITES=0','ide+6 channel=9fff len=1629'):assert v in q.stdout,(name,v)
  n=int(re.search(r'NATIVE manager entry T=(\d+)',q.stdout).group(1));stats.append(n)
  print(name,'NMI PASS',f'loader_T={n}',f'loader_ms_3.5MHz={n/3500:.3f}',flush=True)
  print(next(line for line in q.stdout.splitlines() if line.startswith('NMI seen=')),flush=True)
 print(f'Loader delta: {stats[1]-stats[0]} T ({(stats[1]-stats[0])/3500:.3f} ms at 3.5 MHz)',flush=True)
assert all(sha(p)==s for p,s in original.items())
