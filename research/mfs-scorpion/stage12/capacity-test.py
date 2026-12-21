from pathlib import Path
import subprocess,os,hashlib,random,json,re,shutil
from PIL import Image,ImageChops
r=Path(__file__).resolve().parent
d=r/'capacity';d.mkdir(exist_ok=True)
for f in ('patch-rom.py','loader.asm','ref-build.py'):shutil.copyfile(r/f,d/f)
# Deterministic incompressible-ish synthetic trailing data; no new functionality.
p=(r/'probe.bin').read_bytes()+random.Random(0x4c20).randbytes(820)
(d/'probe.bin').write_bytes(p)
if (d/'capacity.rom').exists():(d/'capacity.rom').unlink()
subprocess.run(['python3',str(d/'patch-rom.py'),str(r/'../stage11/target.rom'),str(d/'capacity.rom'),'--extended'],check=True,cwd=d)
hdi=r/'../stage11/boot.hdi'
def digest(path):
 with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
original=r/'../../project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN'
env=dict(os.environ,BASE_ROM=str(original.resolve()),EXPECTED_KERNEL=str((r/'../stage8/images/saved-kernel.bin').resolve()),MGR_PAYLOAD=str(d/'probe.bin'),GUARD='1')
before=digest(hdi)
p=subprocess.run([str(r/'menu-run-extended'),str(d/'capacity.rom'),'15','0',str(hdi),'ddde3q'],env=env,cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=90)
(d/'run.log').write_bytes(p.stdout);assert p.returncode==0,(p.returncode,p.stdout[-1000:])
s=p.stdout.decode();assert 'LOADED_BYTES 2333 diff=0' in s and 'LOADER PC=3cad' in s
assert 'HOOK_TRACE hook=1 loader=1 ram=1 returned=1' in s and 'WRITE_WATCH outside=0' in s
assert re.search(r'AT_EXIT BANK2_RAM_DIFF=0 SCREEN_DIFF=\d+ NON_SCREEN_DIFF=0',s)
assert 'ATA_WRITES=0' in s and digest(hdi)==before
for f in d.glob('*.ppm'):
 Image.open(f).save(f.with_suffix('.png'));f.unlink()
assert ImageChops.difference(Image.open(d/'key05-3.png'),Image.open(r/'tests/browse_boot/key05-3.png')).getbbox() is None
print('2333-byte synthetic capacity test PASS')
