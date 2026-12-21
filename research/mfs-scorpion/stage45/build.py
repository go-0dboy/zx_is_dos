"""Experimental native TR-DOS secondary CODE loader, not a copy UI."""
from pathlib import Path
import struct,json,hashlib
r=Path(__file__).resolve().parent
p=r.parent/'stage44'
disk=bytearray((p/'MFS-Pentagon-Lab-44-packed.trd').read_bytes())
meta=json.loads((p/'image.json').read_text())
def w(n):return struct.pack('<H',n)
def line(n,b):return struct.pack('>H',n)+w(len(b)+1)+b+b'\r'
basic=disk[4096:4096+meta['basic_bytes']]
end=4+int.from_bytes(basic[2:4],'little')
assert basic[end:end+2]==b'\0\1'
body=bytes(basic[end+4:-1]);clear,launch=body.split(b':',1)
# Native TR-DOS entry via BASIC REM command; numbers use VAL.
load=b'\xf9\xc0\xb0"15619":\xea:\xef"module"\xaf'
basic=basic[:end]+line(1,clear)+line(2,load)+line(3,launch)
assert 24000+len(basic)+512<0x8000
rec=basic+b'\x80\xaa\x01\x00\x00';n=(len(rec)+255)//256
disk[4096:4096+len(rec)]=rec
disk[:16]=b'boot    B'+w(len(basic))+w(len(basic))+bytes([n,0,1])
# Both stand-alone probes are just bytes in this experiment, never executed.
reader=(r.parent/'stage14/probe.bin').read_bytes()
writer=(r.parent/'stage15/probe.bin').read_bytes()
assert 0<len(reader)<=0x600 and 0<len(writer)<=0x9d0
module=reader.ljust(0x600,b'\0')+writer
assert len(module)<0xfd0
m=(len(module)+255)//256;s=16+n
disk[16:32]=b'module  C'+w(0xb000)+w(len(module))+bytes([m,s%16,s//16])
disk[s*256:s*256+len(module)]=module
s+=m;off=2048
disk[off+225:off+231]=bytes([s%16,s//16,0x16,2,(2560-s)&255,(2560-s)>>8])
(r/'MFS-Pentagon-Lab-45-overlay.trd').write_bytes(disk)
(r/'image-layout.h').write_text((p/'image-layout.h').read_text().replace('};\n',f'  {{0xb000, {len(module)}, {(16+n)*256-4096}, {len(module)}, 0}},\n}};\n',1).replace(f'#define BASIC_BOOT_BYTES {meta["basic_bytes"]}',f'#define BASIC_BOOT_BYTES {len(basic)}'))
(r/'parent.h').write_bytes((p/'parent.h').read_bytes())
manifest=dict(sha256=hashlib.sha256(disk).hexdigest(),basic_bytes=len(basic),module_bytes=len(module),module_lba=16+n,reader_address=0xb000,reader_bytes=len(reader),writer_address=0xb600,writer_bytes=len(writer),module_sha256=hashlib.sha256(module).hexdigest(),boot_payload_bytes=meta['payload_bytes'])
(r/'image.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps(manifest,indent=2))
