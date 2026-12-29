"""Boundary and random fixtures through Python codec and exact guest decoder."""
from pathlib import Path
import json,random,tempfile,subprocess
from zxpack import pack,unpack
r=Path(__file__).resolve().parent
assets=json.loads((r/'segments.json').read_text())
decoder=bytes.fromhex(assets['d800'])[0x410:]
assert len(decoder)==68
rng=random.Random(56)
fixtures={}
for n in (1,2,3,127,128,129,255,256,257,1024,4096):
 for name,data in [('zero',bytes(n)),('ramp',bytes(i%251 for i in range(n))),('random',rng.randbytes(n))]:
  fixtures[f'{name}-{n}']=data
for distance in (127,128,129,255,256,257,1023,1024,2047,2048,4095,4096,8192):
 a=rng.randbytes(distance);fixtures[f'distance-{distance}']=a+a[:min(distance,256)]
fixtures['repeat-offset']=b'xyz'*30+b'!xyz'*30+b'?xyz'*30+b'xyz'*100
with tempfile.TemporaryDirectory() as d:
 d=Path(d);(d/'decoder.bin').write_bytes(decoder)
 for name,a in fixtures.items():
  b=pack(a);assert unpack(b,len(a))==a
  (d/'packed.bin').write_bytes(b);(d/'expected.bin').write_bytes(a)
  q=subprocess.run([r/'codec-run',d/'decoder.bin',d/'packed.bin',d/'expected.bin'],capture_output=True,text=True,timeout=20)
  assert q.returncode==0,(name,q.stdout,q.stderr)
  print(name,q.stdout.strip(),flush=True)
