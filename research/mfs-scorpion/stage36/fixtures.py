"""Create synthetic ordinary files for regression; never touch attached drives."""
from pathlib import Path
import struct
r=Path(__file__).resolve().parent
d=r/'fixtures';d.mkdir()
total=980*16*32
header=struct.pack('<8I',0,0,512,total*512,512,32,16,980)
for mode in ('blank','foreign','bad-signature','bad-root'):
    m=bytearray(512)
    if mode=='bad-signature':m[:4]=b'DATA'
    if mode in ('foreign','bad-root'):
        typ=0x0c if mode=='foreign' else 0x53
        m[446:462]=struct.pack('<B3sB3sII',0,b'\0\x20\0',typ,b'\0\xfe\xff',32,total-32)
        m[510:]=bytes.fromhex('55aa')
    with (d/(mode+'.hdi')).open('xb') as f:
        f.write(header.ljust(512,b'\0'));f.write(m)
        f.truncate(512+total*512)
        if mode=='bad-root':f.seek((32+1)*512);f.write(b'BROKEN ROOT')
