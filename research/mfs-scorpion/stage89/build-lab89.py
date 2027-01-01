"""Build private diagnostic from exact Lab88; do not modify previous ROM."""
from pathlib import Path
import hashlib,sys,runpy,json
r=Path(__file__).resolve().parent
prev=runpy.run_path(str(r.parent/'stage86/build-lab86.py'))
def sha(b):return hashlib.sha256(b).hexdigest()
def require(ok,msg):
    if not ok:raise ValueError(msg)
src,out=map(Path,sys.argv[1:3]);raw_mode="--raw" in sys.argv[3:]
require(src.resolve()!=out.resolve(),'refuse to overwrite base')
raw=src.read_bytes();require(sha(raw)=='a31eada395d3113c4306e9453c23d8333cc6f046b68a548289bd1ef16db883ea','wrong Lab88 base')
b=bytearray(raw);base=0x4000
def put(a,data,old=None):
    if old is None:old=b'\xff'*len(data)
    require(b[base+a:base+a+len(data)]==old,'occupied '+hex(a));b[base+a:base+a+len(data)]=data
old,_=prev['assemble']((r.parent/'stage88/transport.asm').read_text(),0xaf7)
transport,_=prev['assemble']((r/'transport.asm').read_text(),0xaf7)
require(len(transport)>=len(old) and len(transport)<=0xe00-0xaf7,'transport size')
put(0xaf7,transport,old+b'\xff'*(len(transport)-len(old)))
code,_=prev['assemble']((r/'select.asm').read_text(),0x3a00)
tab=prev['crc_table']()
require(len(code)<=0x3c30-0x3a00,'code size')
require(0x38b9+len(tab)<=0x3a00,'table size')
put(0x3a00,code);put(0x38b9,tab)
if not raw_mode:put(0x3d8e,b'\xc3\x00\x3a',b'\xc3\xf7\x0a')
require(b[:base]==raw[:base] and b[base+16384:]==raw[base+16384:],'other bank changed')
require(b[base+0x288c:base+0x28d8]==raw[base+0x288c:base+0x28d8],'TRDOS table changed')
out.write_bytes(b)
print(json.dumps(dict(sha256=sha(b),code_bytes=len(code),transport_bytes=len(transport),crc_bytes=len(tab),entry='3d8e',entry_target='0af7' if raw_mode else '3a00',transport='0af7'),indent=2))
