from pathlib import Path
out=Path(__file__).resolve().parent/'probes'
out.mkdir(exist_ok=True)
p=bytearray.fromhex('f3 31 f0 bf af 01 01 00 cd 13 3d 3e 11 32 00 8f')
def call(c,b,track,sec,hl,mark):
    p.extend([1,c,b,0x11,sec,track,0x21,hl&255,hl>>8,0xcd,0x13,0x3d,0x3e,mark,0x32,0,0x8f])
old=bytes(p)
call(5,1,0,8,0xa000,0xa5)
(out/'read.bin').write_bytes(p+b'\x76')
p=bytearray(old)
call(5,1,0,8,0xa000,0x22)
call(6,1,1,1,0xa200,0x33)
call(5,3,1,0,0xa400,0x44)
call(6,2,1,3,0xa200,0x55)
call(5,4,1,2,0xa800,0xa5)
(out/'rw.bin').write_bytes(p+b'\x76')
