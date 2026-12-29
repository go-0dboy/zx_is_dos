"""Decode TR-DOS screenshots with the original ROM3 8x8 character font."""
from pathlib import Path
import sys
rom=Path(sys.argv[1]).read_bytes()[0xc000:0x10000]
assert len(rom)==16384
font={rom[0x3d00+(i-32)*8:0x3d00+(i-31)*8]:chr(i) for i in range(32,128)}
required={'format':['LAB60','2544/2544'],'save':['O.K.'],'cat':['Title: LAB60','1 File(s)','0 Del. File','D:LAB60   <C>  2','2542 Free'],'load':['O.K.']}
baseline={}
for j, folder in enumerate(map(Path,sys.argv[2:])):
    for name, lines in required.items():
        b=(folder/(name+'.scr')).read_bytes()
        assert len(b)>=6144
        def cell(x,y):
            return bytes(b[(((y*8+i)&0xc0)<<5)|(((y*8+i)&7)<<8)|(((y*8+i)&0x38)<<2)|x] for i in range(8))
        screen=[''.join(font.get(cell(x,y),'?') for x in range(32)).strip() for y in range(24)]
        assert all(line in screen for line in lines), (folder,name,screen)
        if j==0: baseline[name]=screen
        else: assert screen==baseline[name],(folder,name)
        print(folder.name,name,'PASS', '; '.join(lines))
assert baseline and len(sys.argv)==5
