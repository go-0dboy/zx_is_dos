from pathlib import Path
from PIL import Image,ImageChops
import sys,json
r=Path(__file__).resolve().parent
rom=Path(sys.argv[1]).read_bytes()
assert len(rom)==65536
b=rom[3*16384:4*16384]
glyph={b[0x3c00+c*8:0x3c00+c*8+8]:chr(c) for c in range(32,127)}
expect={
 'tests/browse_boot/key04-e.png':['MFS PARTITIONS PAGE 00','1 04 pad    00000022 000003DE','2 83 system 00000400 00007E00','3 01 games  00008200 00000A04'],
 'tests/browse_boot/key05-3.png':['TRD COLLECTION PAGE 00','1 01 Disk01 00008202 00000501','2 01 Disk02 00008703 00000501'],
 'tests/last_slot/key05-p.png':['MFS PARTITIONS PAGE 0F','3 01 games  00008200 00000A04'],
 'tests/last_slot/key06-4.png':['MFS PARTITIONS PAGE 0F','3 01 games  00008200 00000A04'],
 'tests/last_slot/key07-3.png':['TRD COLLECTION PAGE 00','1 01 Disk01 00008202 00000501'],
 'tests/last_slot/key08-n.png':['TRD COLLECTION PAGE 01'],
 'tests/bad_child/key05-3.png':['MFS READ ERROR: E6','Q EXIT'],
 'tests/bad_mbr/key04-e.png':['MFS READ ERROR: E2','Q EXIT'],
 'tests/no_disk/key04-e.png':['MFS READ ERROR: E1','Q EXIT']}
result={}
for p,expected in expect.items():
 im=Image.open(r/p).convert('RGB');lines=[]
 for y in range(8):
  row=''
  for x in range(32):
   pix=bytes(sum((im.getpixel((x*8+i,y*8+j))[0]<100)<<(7-i) for i in range(8)) for j in range(8))
   row+=glyph.get(pix,'?')
  lines.append(row.rstrip())
 assert all(x in lines for x in expected),(p,lines)
 result[p]=lines
assert ImageChops.difference(Image.open(r/'tests/last_slot/key05-p.png'),Image.open(r/'tests/last_slot/key06-4.png')).getbbox() is None
(r/'screen-text.json').write_text(json.dumps(result,indent=2))
print('9 screens decoded, invalid slot 64 rejected')
