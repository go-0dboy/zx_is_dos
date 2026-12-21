import sys
from pathlib import Path
from hashlib import sha256
root=Path(sys.argv[1])
ref=Path(sys.argv[2]).read_bytes()
assert sha256(ref).hexdigest()=='5bd58e85399a8ed2e62206b55e94fe7627a1b7e250f588368320ad0f8a65002d'
pat=bytes((i*73+19+(i>>8)*41)&255 for i in range(512))
z=bytes(256)
def check(name,a,b):
    assert a==b,name
    print(name,'PASS',len(a),'bytes')
def ram(name):return (root/(name+'.ppm.ram')).read_bytes()
def ata(name):return (root/(name+'.ata')).read_text()
check('baseline did not read service sector',ram('baseline')[0x2000:0x2100],bytes([0])+bytes([0xcc])*255)
assert 'RTC IN bff7 ff' in ata('baseline')
check('CMOS test read service',ram('cmos2')[0x2000:0x2100],ref[73*512:73*512+256])
assert 'RTC IN bff7 3f adr=0e' in ata('cmos2')
assert 'ATA Read LBA=72' in ata('cmos2')
r=ram('rw')
check('service sector',r[0x2000:0x2100],ref[73*512:73*512+256])
check('odd write readback',r[0x2400:0x2700],z+pat[:256]+z)
check('cross write readback',r[0x2800:0x2c00],z+pat+z)
d=(root/'rw.hdi').read_bytes() if (root/'rw.hdi').exists() else (root.parent/'rw.hdi').read_bytes()
check('odd disk',d[77*512:78*512],z+pat[:256])
check('cross disk1',d[78*512:79*512],z+pat[:256])
check('cross disk2',d[79*512:80*512],pat[256:]+z)
assert len(d)==len(ref)
diff=[i-1 for i in range(len(d)//512) if d[i*512:(i+1)*512]!=ref[i*512:(i+1)*512]]
assert diff==[76,77,78],diff
assert all('ATA Write LBA='+str(i)+' ' in ata('rw') for i in diff)
for case in ['baseline','cmos2','rw']:
    assert 'phase=a5' in (root/(case+'.log')).read_text()
print('changed LBA:',diff,'PASS')
print('result SHA256:',sha256(d).hexdigest())
