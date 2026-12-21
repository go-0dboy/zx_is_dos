from pathlib import Path
import struct,shutil,hashlib
from configure_profile import get_profile
src=Path('../stage7/cf.hdi')
scratch=Path('corrupt-test.hdi')
assert not scratch.exists()
with src.open('rb') as i,scratch.open('xb') as o:
    o.truncate(src.stat().st_size)
    # Copy only sectors whose content matters to the fixture. The rest are zero.
    for lba in [-1,0,2,32,33,58,33280,33281]:
        i.seek((lba+1)*512);o.seek((lba+1)*512);o.write(i.read(512))
assert get_profile(scratch,{2:1})==(16,32,1024,{2:(2,64512)})
def corrupt(lba,pos,data,msg):
    with scratch.open('r+b') as f:
        f.seek((lba+1)*512+pos);old=f.read(len(data));f.seek(-len(old),1);f.write(data)
    try:
        try: get_profile(scratch,{2:1})
        except ValueError as e: print(msg,'REJECT:',e)
        else: raise AssertionError(msg+' accepted')
    finally:
        with scratch.open('r+b') as f:f.seek((lba+1)*512+pos);f.write(old)
corrupt(0,510,b'\0\0','MBR signature')
corrupt(0,450,b'\x0b','MBR type')
corrupt(2,0,b'\x01','MOA CRC')
corrupt(33,510,b'\0\0','MFS marker')
corrupt(32,16+1,struct.pack('<I',1000),'overlapping partition')
corrupt(32,16+1,struct.pack('<IBI',1025,0,32255),'unaligned partition')
corrupt(32,16+6,struct.pack('<I',0),'empty partition')
corrupt(32,16+6,struct.pack('<I',0xFFFFFFFF),'overflowed extent')
corrupt(32,16+6,struct.pack('<I',32257),'overlapping GAMES')
corrupt(32,16,b'\x01','wrong partition type')
for mapping in ({2:0},{2:2},{2:1,3:1},{8:1},{2:42},{}):
    try:get_profile(scratch,mapping)
    except ValueError as e:print('mapping',mapping,'REJECT:',e)
    else:raise AssertionError(mapping)
assert get_profile(scratch,{2:1})==(16,32,1024,{2:(2,64512)})
scratch.unlink()
print('16 negative cases PASS; positive profile restored')
