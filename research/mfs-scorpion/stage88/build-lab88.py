"""Build isolated transport diagnostic; keep normal TR-DOS and manager untouched."""
from pathlib import Path
import hashlib,sys,runpy,json
r=Path(__file__).resolve().parent
asm=runpy.run_path(str(r.parent/'stage86/build-lab86.py'))['assemble']
def require(x,msg):
    if not x:raise SystemExit(msg)
def sha(x):return hashlib.sha256(x).hexdigest()
src,out=map(Path,sys.argv[1:]);require(src.resolve()!=out.resolve(),'never overwrite base')
raw=src.read_bytes();require(sha(raw)=='a5b1986a40426b1715fdbbc4f07fabdef0b5ed8d1fb260051becf8307f8cf168','wrong base')
code,labels=asm((r/'transport.asm').read_text(),0xaf7)
print('code',len(code),'bytes',file=sys.stderr)
require(len(code)<=0xe00-0xaf7,'code too large')
b=bytearray(raw);base=0x4000
require(b[base+0xaf7:base+0xaf7+len(code)]==bytes([255])*len(code),'occupied')
require(b[base+0x3d8e:base+0x3d91]==b'\xff\0\0','occupied gate')
require(b[base+0x3d30]==0xc9,'return gateway is not RET')
b[base+0xaf7:base+0xaf7+len(code)]=code;b[base+0x3d8e:base+0x3d91]=b'\xc3\xf7\x0a'
require(b[:base]==raw[:base] and b[base+16384:]==raw[base+16384:],'other ROM bank changed')
require(b[base+0x288c:base+0x28d8]==raw[base+0x288c:base+0x28d8],'TRDOS table changed')
out.write_bytes(b)
print(json.dumps(dict(sha256=sha(b),code_bytes=len(code),entry='3d8e',return_gate='3d30',ram_stub='5cbf..5cc1'),indent=2))
