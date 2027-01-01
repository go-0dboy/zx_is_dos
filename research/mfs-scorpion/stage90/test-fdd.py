"""Stock TR-DOS reads patterned sector with no IDE attached."""
from pathlib import Path
import hashlib,tempfile,subprocess
r=Path(__file__).resolve().parent
import sys
with tempfile.TemporaryDirectory() as tmp:
 d=Path(tmp);p=d/'test.trd'
 b=bytearray(655360);b[2274:2280]=bytes([1,0x16,0,0xf0,9,0x10]);b[2293:2301]=b'LAB89-00'
 pattern=hashlib.shake_256(b'Lab89 FDD').digest(256);b[2304:2560]=pattern;p.write_bytes(b)
 q=subprocess.run([str(r.parent/'stage87/api-run'),str(r/'lab90-test.local'),str(p),str(r.parent/'stage88/reference/pattern.hdi') if '--hdd' in sys.argv else '-','0','0','9','1','5'],cwd=d,capture_output=True,text=True,timeout=120)
 print(q.stdout, end='');assert q.returncode==0,q.stderr
 assert (d/'output.bin').read_bytes()==pattern
 assert 'FDC_READ=1' in q.stdout and 'ATA_READ=0' in q.stdout and 'BC=0000' in q.stdout
 assert p.read_bytes()==b
 print('FDD patterned sector PASS')
