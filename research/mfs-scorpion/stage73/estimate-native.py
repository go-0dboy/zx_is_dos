"""Measure the changed manager against Lab70's unchanged ROM placement."""
from pathlib import Path
import hashlib,json,sys,tempfile
r=Path(__file__).resolve().parent;m=r/'manager'
sys.path[:0]=[str(m),str(r)]
from zxpack import unpack
from pack_dp import build_encoder
from pack_dict import pack_dict
d=json.loads((m/'image.json').read_text());t=(m/'MFS-Pentagon-Lab-73.trd').read_bytes()
rom=Path(sys.argv[1]).read_bytes()
assert len(rom)==524288 and hashlib.sha256(rom).hexdigest()=='96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97'
data=[]
for s in d['segments']:
 b=t[4096+s['offset']:4096+s['offset']+s['stored_length']]
 data.append((s,unpack(b,s['length']) if s['packed']==2 else b))
start,end=0x8c20,0xb81c
merged=bytearray(end-start);hi=bytearray(0xd613-0xc700)
for s,raw in data:
 a=s['address']
 if start<=a<end:merged[a-start:a-start+len(raw)]=raw
 if 0xc700<=a<0xd613:hi[a-0xc700:a-0xc700+len(raw)]=raw
assert len(merged)==end-start and len(hi)==0xd613-0xc700
with tempfile.TemporaryDirectory() as tmp:
 exe=build_encoder(tmp,'pack-dict.cpp')
 x,refs=pack_dict(bytes(merged),rom[0xc000+start-32640:0x10000],start-0x4000,exe)
 print('low',len(x),'refs',refs,flush=True)
 y,refs=pack_dict(bytes(hi),bytes(merged),0xc700-end,exe)
 print('high',len(y),'refs',refs,flush=True)
 payload=len(x)+len(y)+(7664-5170-1366)
 print('payload',payload,'delta_vs_Lab72',payload-7688,'deficit_vs_Lab69_capacity',payload-7689,'fits checked cuts',payload<=7689,flush=True)
