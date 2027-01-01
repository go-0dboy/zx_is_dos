"""Compare native-size fixed window regions; ignores changing names/disk sizes."""
from PIL import Image
import sys
from pathlib import Path
def native(path):
    im=Image.open(path).convert('RGB')
    assert im.width%256==0 and im.height%192==0
    return im.resize((256,192),Image.Resampling.NEAREST)
ref,actual=map(native,sys.argv[1:3])
regions={'left frame':(16,40,24,160),'right frame':(232,40,240,160),'bottom frame':(16,160,240,168),'selected back row':(32,48,224,56)}
for name,(x1,y1,x2,y2) in regions.items():
    n=(x2-x1)*(y2-y1)
    diff=sum(ref.getpixel((x,y))!=actual.getpixel((x,y)) for y in range(y1,y2) for x in range(x1,x2))
    print(f'{name}: {diff}/{n} different pixels')
    assert diff==0,name
