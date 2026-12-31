"""Actual MFS entry/return then boot installed iS-DOS from the same HDD."""
from pathlib import Path
import os,tempfile,subprocess,hashlib
r=Path(__file__).resolve().parent
base=Path(os.environ['LAB49_ROM512']).resolve();boot=Path(os.environ['LAB57_BOOT_HDI']).resolve();kernel=Path(os.environ['LAB57_KERNEL']).resolve()
rom=Path(os.environ['MFS_ROM512']).resolve()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(boot)=='826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137'
assert sha(kernel)=='97eb0e1be53fda6c0a7cf51fb09ff07327e3957071e35fb74ec143fe176679ae'
before=sha(boot)
with tempfile.TemporaryDirectory() as tmp:
 d=Path(tmp);target=d/'native64.rom';target.write_bytes(rom.read_bytes()[6*65536:7*65536])
 env={**os.environ,'MFS_ROM_SLOT':'6','BASE_ROM':str(base),'EXPECTED_KERNEL':str(kernel),'MGR_PAYLOAD':str(r/'manager/copy.bin'),'GUARD':'1','CHECK_REGION':'1','NATIVE_SEQUENCE':'1','VERIFY':'1'}
 q=subprocess.run([r/'preserve-run',target,'15','0',boot,'dddeqdde'],cwd=d,env=env,capture_output=True,text=True,timeout=180)
 assert q.returncode==0,(q.stdout[-3000:],q.stderr)
 for v in ('NATIVE manager entry','NATIVE manager return','STAGE seen=1 diff=0','ATA_WRITES=0','ide+6 channel=9fff len=1629','HOOK_TRACE hook=1 loader=0 ram=1 returned=1'):assert v in q.stdout,(v,q.stdout[-3000:])
 assert sha(boot)==before
 print(next(v for v in q.stdout.splitlines() if v.startswith("MENU_READY after Q")))
 print('MFS → Q → HDD Boot PASS; 25600 kernel bytes identical, ide+6 length 1629, no ATA writes, HDI unchanged')
