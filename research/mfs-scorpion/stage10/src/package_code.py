from pathlib import Path
import struct,hashlib,functools,operator,json
r=Path(__file__).parent
p=(r/'probe.bin').read_bytes()
assert len(p)<4096
# Standard CODE TAP: named HDDMGR, address #8000. Load and launch manually.
def block(flag,data):
 b=bytes([flag])+data
 return struct.pack('<H',len(b)+1)+b+bytes([functools.reduce(operator.xor,b,0)])
h=bytes([3])+b'HDDMGR    '+struct.pack('<HHH',len(p),0x8000,0x8000)
(r/'HDDMGR.tap').write_bytes(block(0,h)+block(255,p))
d=bytearray(655360);n=(len(p)+255)//256
d[:16]=b'HDDMGR  C'+struct.pack('<HHBBB',0x8000,len(p),n,0,1)
d[4096:4096+len(p)]=p
free=2544-n
d[0x8e1:0x8e8]=bytes([n,1,0x16,1,free&255,free>>8,0x10]);d[0x8f5:0x8fd]=b'HDDMGR10'
(r/'HDDMGR.trd').write_bytes(d)
rom=(r/'../stage3/target-061.rom').read_bytes()
assert hashlib.sha256(rom).hexdigest()=='5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93'
assert rom[0xa744:0xa755]==bytes.fromhex('05003128011628026c2803852804471b06')
(r/'menu-analysis.json').write_text(json.dumps({'rom_sha256':hashlib.sha256(rom).hexdigest(),'physical_bank':2,'table_cpu_address':'2744','entries':[[0,'2831'],[1,'2816'],[2,'286C'],[3,'2885'],[4,'1B47']],'calculator_text_cpu_address':'2778','calculator_target_static':'2885','runtime_hook_verified':False},indent=2))
print('code',len(p),'sha256',hashlib.sha256(p).hexdigest(),'TAP',len(h),'header bytes','TRD sectors',n)
