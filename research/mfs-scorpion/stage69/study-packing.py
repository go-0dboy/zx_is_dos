"""Offline alternatives, NOT changes to the selected ROM."""
from pathlib import Path
import sys,json,tempfile
r=Path(__file__).resolve().parent
sys.path.insert(0,str(r/'manager'))
from zxpack import unpack
from pack_dp import best_pack,build_encoder
d=json.loads((r/'manager/image.json').read_text());t=(r/'manager/MFS-Pentagon-Lab-66.trd').read_bytes()
m={}
for s in d['segments']:
    b=t[4096+s['offset']:4096+s['offset']+s['stored_length']]
    m[s['address']]=unpack(b,s['length']) if s['packed']==2 else b
def group(a,b):
    data=bytearray(b-a)
    for p,v in m.items():
        if a<=p<b:data[p-a:p-a+len(v)]=v
    return bytes(data)
lo=group(0x8c20,0xb81c);hi=group(0xc600,0xd613)
font=m[0xd800][:1040];glyphs=unpack(font,2048)
with tempfile.TemporaryDirectory() as tmp:
    a=build_encoder(tmp);b=build_encoder(tmp,'pack-beam.cpp')
    for name,data,expected in [
      ('lo+hi',lo+hi,6574),('hi+lo',hi+lo,6579),
      ('lo-reversed',lo[::-1],5189),('hi-reversed',hi[::-1],1404),
      ('hi-font',hi+bytes(0xd800-0xd613)+font,2473),('font-repack',glyphs,1042)]:
        p=best_pack(data,a,b);assert unpack(p,len(data))==data and len(p)==expected
        print(name,len(data),len(p),flush=True)
