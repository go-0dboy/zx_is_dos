"""Experimental, exact base revision only; never edit input ROM."""
from pathlib import Path
import struct,hashlib,sys,json,runpy,inspect
r=Path(__file__).resolve().parent
src,dst=map(Path,sys.argv[1:3]); extended=sys.argv[3:]==["--extended"]; assert len(sys.argv)==3 or extended; raw=src.read_bytes()
assert len(raw)==65536 and hashlib.sha256(raw).hexdigest()=='5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93'
assert not dst.exists()
rom=bytearray(raw)
def w(n): return struct.pack('<H',n)
regions=[]
def put(bank,a,b,expected=None):
 i=bank*16384+a
 assert expected is None or rom[i:i+len(b)]==expected
 rom[i:i+len(b)]=b;regions.append({'bank':bank,'address':hex(a),'bytes':len(b)})
def ff(bank,a,b):put(bank,a,b,b'\xff'*len(b))
payload=(r/'probe.bin').read_bytes()
assert len(payload)<=0xae0 # up to 56FF; leaves 256-byte stack
# Dynamic programming: literals 1..127, 2-byte matches 3..18, distance 1..2047.
# Minimize stream byte count; split only between tokens.
def pack(data):
 n=len(data);cost=[0]*(n+1);choice=[None]*n
 for i in range(n-1,-1,-1):
  best=10**9
  for length in range(1,min(127,n-i)+1):
   v=1+length+cost[i+length]
   if v<best:best=v;choice[i]=(length,0)
  for j in range(max(0,i-2047),i):
   count=0
   while count<min(18,n-i) and data[j+count]==data[i+count]:count+=1
   for length in range(3,count+1):
    v=2+cost[i+length]
    if v<best:best=v;choice[i]=(length,i-j)
  cost[i]=best
 out=[];i=0
 while i<n:
  length,distance=choice[i]
  if distance:out.append(bytes([0x80+((length-3)<<3)+(distance>>8),distance&255]))
  else:out.append(bytes([length])+data[i:i+length])
  i+=length
 assert sum(map(len,out))==cost[0]
 return out
# Use existing 2-pass subset assembler with loader origin; verify branches.
ns=runpy.run_path(str(r/'ref-build.py'))
load_addr=0x3cad if extended else 0x0af7
s=inspect.getsource(ns['assemble']).replace('origin=0x4c20',f'origin={load_addr}')
s=s.replace("elif op=='djnz':b(0x10,n(x)-(origin+len(out)+2))","""elif op in ('jr','djnz'):
    disp=n(y)-(origin+len(out)+2)
    assert not phase or -128<=disp<=127,(line,disp)
    b(0x10 if op=='djnz' else 0x18 if len(a)==1 else 0x20+8*CC[x],disp)""")
exec(s,ns)
source=(r/'loader.asm').read_text()
if extended:
 source=source.replace('org $0af7','org $3cad').replace('    ld hl,packed1','    ld hl,$083f').replace('    ld hl,$38b9\n    call unpack','    ld hl,$0af7\n    call unpack\n    ld hl,$38b9\n    call unpack',1)
loader,labels=ns['assemble'](source)
slots=[(0x083f,450),(0x0af7,777),(0x38b9,887)] if extended else [(0x0af7+len(loader),777-len(loader)),(0x38b9,887)]
if extended:assert len(loader)<=77
tokens=pack(payload);chunks=[];at=0
for addr,cap in slots:
 chunk=bytearray()
 while at<len(tokens) and len(chunk)+len(tokens[at])+1<=cap:
  chunk.extend(tokens[at]);at+=1
 chunk.append(0);chunks.append(chunk)
assert at==len(tokens)
def decode(chunks):
 out=bytearray()
 for chunk in chunks:
  i=0
  while i<len(chunk):
   token=chunk[i];i+=1
   if token==0:assert i==len(chunk);break
   if token<128:out.extend(chunk[i:i+token]);i+=token
   else:
    off=((token&7)<<8)|chunk[i];i+=1;assert 0<off<=len(out)
    for j in range(((token>>3)&15)+3):out.append(out[-off])
 return bytes(out)
assert decode(chunks)==payload
# Entry copies 10-byte paging trampoline into bitmap, then executes it.
tramp=bytes.fromhex('01fd7f3e10ed79c3883d')
entry=b'\xf3\x21'+w(0x2885+15)+b'\x11'+w(0x4c20)+b'\x01'+w(len(tramp))+b'\xed\xb0\xc3'+w(0x4c20)
assert len(entry)==15
put(2,0x2885,entry+tramp,raw[0xa885:0xa885+len(entry+tramp)])
label=b'HDD MFS   ';put(2,0x2778,label[:-1]+bytes([label[-1]|128]),b'Calculato\xf2')
ff(1,0x3d88,b'\xc3'+w(load_addr))
if extended:
 ff(1,load_addr,loader)
 for (addr,cap),chunk in zip(slots,chunks):ff(1,addr,chunk)
else:
 ff(1,load_addr,loader+chunks[0]);ff(1,slots[1][0],chunks[1])
dst.write_bytes(rom)
meta=dict(payload=len(payload),packed=sum(map(len,chunks)),loader=len(loader),chunks=list(map(len,chunks)),
          remaining=sum(cap for addr,cap in slots)-sum(map(len,chunks)),patched_sha256=hashlib.sha256(rom).hexdigest(),modified_bytes=sum(a!=b for a,b in zip(raw,rom)),regions=regions,
          extended=extended,loader_addr=hex(load_addr),stream_capacity=sum(cap for addr,cap in slots))
(r/('patch-analysis-extended.json' if extended else 'patch-analysis.json')).write_text(json.dumps(meta,indent=2))
print(json.dumps(meta,indent=2))
