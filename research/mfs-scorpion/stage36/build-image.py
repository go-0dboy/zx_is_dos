"""Repack verified Lab35 chunks, replacing just the browser, no new write commands."""
import hashlib,json,re,struct,subprocess
from pathlib import Path
r=Path(__file__).resolve().parent
lab=r.parent/'stage35'
def sha(b):return hashlib.sha256(b).hexdigest()
def w(x):return struct.pack('<H',x)
disk=(lab/'MFS-Pentagon-Lab-35.trd').read_bytes()
meta=json.loads((lab/'image.json').read_text())
assert len(disk)==655360 and sha(disk)==meta['sha256']=='f62d35e049fc1dea1577211db7de4a258780ab284f7d2338ac0bfde3569a919e'
subprocess.run(['python3',str(r/'build-browser.py')],check=True)
parent=bytearray((r/'parent.bin').read_bytes())
h=(r/'parent.h').read_text()
n=int(re.search(r'#define P_PARENT_END 0x([0-9a-f]+)',h)[1],16)
target=bytes.fromhex('c31c28')
assert parent.count(target)==1
p0=parent.index(target)
assert parent[p0-10:p0]==bytes.fromhex('31ff5b01fd7f3e07ed79')
parent[p0:p0+3]=bytes.fromhex('c30000')
chunks=[]
for x in meta['segments']:
    a=x['offset']+4096;b=disk[a:a+x['length']]
    assert sha(b)==x['sha256']
    if x['name']=='browser':b=bytes(parent[:n-0x8c20])
    elif x['name']=='browser common':assert b==parent[0x9400-0x8c20:]
    chunks.append((x['address'],b,x['name']))
s=(lab/'build-image.py').read_text().split('chunks.sort()',1)[1]
s=s.split('wait_sig=bytes.fromhex',1)[0].replace('MFS-Pentagon-Lab-35.trd','MFS-Pentagon-Lab-36-diag.trd')
exec(compile('chunks.sort()'+s,str(lab/'build-image.py'),'exec'))
addr=int(re.search(r'#define P_ERROR_WAIT 0x([0-9a-f]+)',h)[1],16)
with (r/'image-layout.h').open('a') as f:f.write(f'#define BROWSER_ERROR_WAIT 0x{addr:04x}\n')
print(f'{p.name} {sha(disk)} BASIC={len(basic)} payload={len(payload)} loader={len(loader)} sectors={n}')
