"""Pack the verified MFS RAM payload in a TR-DOS auto-start BASIC BOOT file."""
from pathlib import Path
import hashlib,json,re,struct,subprocess,tempfile
r=Path(__file__).resolve().parent
root=r.parent
def z(p):return (root/p).read_bytes()
def sha(b):return hashlib.sha256(b).hexdigest()
def w(x):return struct.pack('<H',x)
def build(p):subprocess.run(['python3',str(root/p)],check=True)
for p in ('stage24/build-shared.py','stage31/extract-transition.py','stage33/build-nav.py','stage33/build-parent.py','stage34/extract-font.py'):
    build(p)
def extract(stage,script,link=False):
    with tempfile.TemporaryDirectory(prefix='.lab35-',dir=root) as d:
        path=Path(d)/script;path.write_bytes(z(f'{stage}/{script}'))
        if link:
            (Path(d)/'native').symlink_to(root/'stage31/stock',target_is_directory=True)
            (Path(d)/'private').mkdir()
        subprocess.run(['python3',str(path)],check=True)
        return {p.name:p.read_bytes() for p in (Path(d)/'private').glob('*.bin')}
frame=extract('stage28','extract-frame.py')
menu=bytearray(extract('stage29','extract-menu.py',True)['menu.bin'])
assert menu[7:10]==bytes.fromhex('cd3dca')
menu[8:10]=bytes.fromhex('50d4')
parent=bytearray(z('stage33/parent.bin'))
# Standalone boot replaces the caller's BASIC/TR-DOS context and disables IRQ.
# Return via the unchanged cold-entry ROM2, not the warm #281C entry.
target=bytes.fromhex('c31c28')
assert parent.count(target)==1
p0=parent.index(target)
assert parent[p0-10:p0]==bytes.fromhex('31ff5b01fd7f3e07ed79')
parent[p0:p0+3]=bytes.fromhex('c30000')
parent=bytes(parent)
code_end=int(re.search(r'#define P_PARENT_END 0x([0-9a-f]+)',(root/'stage33/parent.h').read_text())[1],16)
raw=z('stage31/stock/frame.bin')
assert len(raw)==16128
template=raw[68:84]+raw[100:164]
# Private input: only the two observed display descriptors, not a screen/RAM dump.
startup=bytes.fromhex('f3 31e0ff 2100d8 1100e0 cd10dc cd0848 c3208c')
chunks=[
 (0x4800,z('stage24/scanner.bin'),'scanner'),
 (0x5400,z('stage24/common.bin'),'scanner common'),
 (0x8c20,parent[:code_end-0x8c20],'browser'),
 (0x9400,parent[0x9400-0x8c20:],'browser common'),
 (0xc700,z('stage27/private/glyph-relocated.bin'),'glyph'),
 (0xc850,frame['rst10-adapter.bin'],'renderer bridge'),
 (0xc900,frame['frame-relocated.bin'],'frame'),
 (0xca00,bytes(menu),'menu'),
 (0xcb60,z('stage31/transition.bin'),'transition'),
 (0xcd00,z('stage33/nav.bin'),'navigation'),
 (0xd400,z('stage33/modal.bin'),'caller bridge'),
 (0xd500,template,'frame descriptor template'),
 (0xd600,startup,'font decode then scanner/browser'),
 (0xd800,z('stage34/packed-font.bin'),'font stream and decoder'),
 (0xe8a0,bytes.fromhex('b0e8 0000 0300 00 02 9a 00')+template[16+47:16+48]+bytes.fromhex('00 00e8 0000 95ca'),'menu state'),
 (0xea03,w(0xe000),'font pointer'),
]
chunks.sort()
for i,(a,b,_) in enumerate(chunks):
    assert b and a+len(b)<=0x10000
    if i:assert chunks[i-1][0]+len(chunks[i-1][1])<=a
# Interpreter entry (USR PROG+5) remains below #8000, even when paging high RAM.
prefix=bytes.fromhex('f3 01fd7f 3e16 ed79')
suffix=bytes.fromhex('c300d6')
def copy(off,a,n):
    return bytes.fromhex('2a535c11')+w(off)+bytes.fromhex('1911')+w(a)+b'\x01'+w(n)+bytes.fromhex('edb0')
offset=5+len(prefix)+len(suffix)+len(chunks)*len(copy(0,0,0))
loader=bytearray(prefix);payload=bytearray();manifest=[]
for a,b,name in chunks:
    loader+=copy(offset+len(payload),a,len(b))
    manifest.append(dict(address=a,length=len(b),offset=offset+len(payload),name=name,sha256=sha(b)))
    payload+=b
loader+=suffix
assert offset==5+len(loader)
def line(n,b):return struct.pack('>H',n)+w(len(b)+1)+b+b'\r'
basic=line(0,b'\xea'+loader+payload)+line(1,b'\xfd\xb0"32767":\xf9\xc0(\xbe\xb0"23635"+\xb0"256"*\xbe\xb0"23636"+\xb0"5")')
assert 24000+len(basic)+512<0x8000,(len(basic),)
# TR-DOS type B: catalog length plus five-byte auto-start trailer, line 1.
record=basic+b'\x80\xaa\x01\x00\x00'
n=(len(record)+255)//256
disk=bytearray(655360)
disk[:16]=b'boot    B'+w(len(basic))+w(len(basic))+bytes([n,0,1])
# Use the standard Lab18 TRD directory fields: the first word is the BASIC
# size, the second is the bytes to load. Autostart trailer is outside that size.
disk[4096:4096+len(record)]=record
s=8*256
disk[s+225:s+231]=bytes([(16+n)%16,(16+n)//16,0x16,1,(2544-n)&255,(2544-n)>>8])
disk[s+231]=0x10;disk[s+233:s+242]=b' '*9;disk[s+245:s+253]=b'MFS LAB '
assert disk[4096+len(basic):4096+len(basic)+4]==bytes.fromhex('80aa0100')
p=r/'MFS-Pentagon-Lab-35.trd';p.write_bytes(disk)
meta={'sha256':sha(disk),'basic_bytes':len(basic),'loader_bytes':len(loader),'payload_bytes':len(payload),'allocated_sectors':n,'segments':manifest}
(r/'image.json').write_text(json.dumps(meta,indent=2)+'\n')
(r/'image-layout.h').write_text('''static const Chunk chunks[]={
'''+''.join(f'  {{0x{x["address"]:04x}, {x["length"]}, {x["offset"]}}},\n' for x in manifest)+'};\n'+f'#define Z80_PAYLOAD_BYTES {len(payload)}\n#define BASIC_BOOT_BYTES {len(basic)}\n')
wait_sig=bytes.fromhex('01fefb ed78 cb47 20f7 c3')
assert parent.count(wait_sig)==1
with (r/'image-layout.h').open('a') as h:
    h.write(f'#define BROWSER_ERROR_WAIT 0x{0x8c20+parent.index(wait_sig):04x}\n')
print(f'{p.name} {sha(disk)} BASIC={len(basic)} payload={len(payload)} loader={len(loader)} sectors={n}')
