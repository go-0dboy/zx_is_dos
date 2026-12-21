from pathlib import Path
import struct,re
ROOT=Path(__file__).parent
# Small two-pass assembler for the subset used in this test. Source is standard Z80 ASM.
R={'b':0,'c':1,'d':2,'e':3,'h':4,'l':5,'(hl)':6,'a':7}; P={'bc':0,'de':1,'hl':2,'sp':3}; CC={'nz':0,'z':1,'nc':2,'c':3}
def assemble(src,origin=0x8000):
 labels={}
 for phase in (0,1):
  out=bytearray()
  def n(s):
   s=s.strip();
   if '+' in s:
    l,r=s.split('+',1);return n(l)+n(r)
   return int(s[1:],16) if s.startswith('$') else int(s) if s.isdigit() else labels.get(s,0) if not phase else labels[s]
  def b(*v):out.extend(x&255 for x in v)
  def w(x): b(x,x>>8)
  for line in src.splitlines():
   line=line.split(';',1)[0].strip().lower()
   if not line:continue
   if line.endswith(':'):
    if not phase: labels[line[:-1]]=origin+len(out)
    continue
   op,_,s=line.partition(' '); a=[x.strip() for x in s.split(',')]; x=a[0]; y=a[-1]
   if op=='org': assert n(x)==origin
   elif op=='pad':b(*([0]*(n(x)-origin-len(out))))
   elif op=='db': b(*[n(i) for i in a])
   elif op=='dw': w(n(x))
   elif op=='defs':b(*([0]*n(x)))
   elif op=='ld':
    if x=='a' and y=='(de)':b(0x1a)
    elif x=='(de)' and y=='a':b(0x12)
    elif x in R and y in R:b(0x40+R[x]*8+R[y])
    elif x in P and not y.startswith('('):b(1+16*P[x]);w(n(y))
    elif x=='a' and y.startswith('('):b(0x3a);w(n(y[1:-1]))
    elif x=='hl' and y.startswith('('):b(0x2a);w(n(y[1:-1]))
    elif x in P and y.startswith('('):b(0xed,0x4b+16*P[x]);w(n(y[1:-1]))
    elif x.startswith('(') and y in P and y!='hl':b(0xed,0x43+16*P[y]);w(n(x[1:-1]))
    elif x.startswith('(') and x!='(hl)' and y=='a':b(0x32);w(n(x[1:-1]))
    elif x.startswith('(') and y=='hl':b(0x22);w(n(x[1:-1]))
    elif x in R:b(6+8*R[x],n(y))
    else:raise ValueError(line)
   elif op in ('inc','dec'):
    if x in P:b((3 if op=='inc' else 11)+16*P[x])
    else:b((4 if op=='inc' else 5)+8*R[x])
   elif op=='sub':b(0x90+R[x] if x in R else 0xd6);b(*([] if x in R else [n(x)]))
   elif op in ('and','or','xor','cp'):
    k={'and':0,'xor':1,'or':2,'cp':3}[op];b((0xa0+8*k+R[x]) if x in R else (0xe6+8*k));
    if x not in R:b(n(x))
   elif op=='add':
    if x=='hl':b(9+16*P[y])
    elif x=='a':b(0x80+R[y] if y in R else 0xc6);b(*([] if y in R else [n(y)]))
    else:raise ValueError(line)
   elif op in ('adc','sbc'):assert x=='hl';b(0xed,(0x4a if op=='adc' else 0x42)+16*P[y])
   elif op in ('srl','rl','sla','rr'):b(0xcb,{'srl':0x38,'rl':0x10,'sla':0x20,'rr':0x18}[op]+R[x])
   elif op=='ex':b(0xeb if x=='de' and y=='hl' else 0x08)
   elif op=='djnz':b(0x10,n(x)-(origin+len(out)+2))
   elif op=='bit':b(0xcb,0x40+8*n(x)+R[y])
   elif op in ('jp','call'):
    b((0xc3 if op=='jp' else 0xcd) if len(a)==1 else (0xc2 if op=='jp' else 0xc4)+8*CC[x]);w(n(y))
   elif op=='ret':b(0xc9 if not x else 0xc0+8*CC[x])
   elif op in ('push','pop'):b((0xc5 if op=='push' else 0xc1)+16*({'af':3,**P}[x]))
   elif op=='ini':b(0xed,0xa2)
   elif op=='in':
    assert x=='a'
    if y=='(c)':b(0xed,0x78)
    else:b(0xdb,n(y[1:-1]))
   elif op=='out':
    assert y=='a'
    if x=='(c)':b(0xed,0x79)
    else:b(0xd3,n(x[1:-1]))
   elif op=='rst':b(0xc7+n(x))
   elif op in ('di','ei','scf','rrca','ldir','exx','nop','cpl','rlca','halt'):b(*{'di':[0xf3],'ei':[0xfb],'scf':[0x37],'rrca':[0x0f],'ldir':[0xed,0xb0],'exx':[0xd9],'nop':[0],'cpl':[0x2f],'rlca':[0x07],'halt':[0x76]}[op])
   else:raise ValueError(line)
 return bytes(out),labels

def trd(code,labels):
 # Monoblock BASIC with bootstrap and compact machine code in REM,
 # as in supplied RUN_IS.scl (no appended sector read needed).
 # Copy only the occupied program and relocated-driver ranges.
 main=code[:labels['main_end']-0x8000]
 # The omitted RAM gap contains only alignment padding; no references.
 driver=code[0x3000:]
 # LD HL,(PROG); LD DE,offset; ADD HL,DE; LD DE,dst; LD BC,len; LDIR
 def copy(off,dst,n):
  return bytes.fromhex('2a535c11')+struct.pack('<H',off)+b'\x19\x11'+struct.pack('<H',dst)+b'\x01'+struct.pack('<H',n)+b'\xed\xb0'
 bootstrap=copy(5+33,0x8000,len(main))+copy(5+33+len(main),0xb000,len(driver))+b'\xc3\x00\x80'
 assert len(bootstrap)==33
 def line(num,body):
  return struct.pack('>H',num)+struct.pack('<H',len(body)+1)+body+b'\r'
 basic=line(0,b'\xea'+bootstrap+main+driver)+line(1,b'\xfd\xb0"32767":\xf9\xc0(\xbe\xb0"23635"+\xb0"256"*\xbe\xb0"23636"+\xb0"5")')
 assert 23867+len(basic)+256<32768
 header=basic+b'\x80\xaa\x01\x00'
 payload=header; sectors=(len(payload)+255)//256
 disk=bytearray(655360)
 disk[:16]=b'NEMODIAGB'+struct.pack('<HHBBB',len(basic),len(basic),sectors,0,1)
 disk[4096:4096+len(payload)]=payload
 s=8*256; nextpos=16+sectors
 disk[s+225:s+231]=bytes([nextpos%16,nextpos//16,0x16,1,(2544-sectors)&255,(2544-sectors)>>8]);disk[s+231]=0x10;disk[s+233:s+242]=b' '*9;disk[s+245:s+253]=b'NEMODIAG'
 (ROOT/'NEMODIAG.scl').write_bytes(b'SINCLAIR'+bytes([1])+disk[:14]+payload.ljust(sectors*256,b'\0')+struct.pack('<I',sum(b'SINCLAIR'+bytes([1])+disk[:14]+payload.ljust(sectors*256,b'\0'))))
 return disk
if __name__=='__main__':
 import hashlib,json
 raw=(ROOT/'candidate-ide+5.blk').read_bytes()
 assert len(raw)==1122 and raw[0x3e8:0x3ec]==bytes.fromhex('ffffff0f')
 driver=bytearray(raw[:0x3e8]);delta=0xa000
 for i in range(0x3ec,len(raw),2):
  off=int.from_bytes(raw[i:i+2],'little')-0x1000
  val=int.from_bytes(driver[off+1:off+3],'little')
  assert 0x1000<=val<0x13e8, (off,val)
  driver[off+1:off+3]=(val+delta).to_bytes(2,'little')
 src=(ROOT/'nemotest.asm').read_text()
 # Resolve shim address, then patch only the two external kernel calls.
 placeholder=src+'\npad $b000\n'+ '\n'.join('db '+','.join(str(v) for v in driver[j:j+32]) for j in range(0,len(driver),32))+'\n'
 _,labels=assemble(placeholder)
 for off in (0x8b,0x26f):
  assert driver[off:off+3]==bytes.fromhex('0e10d7')
  driver[off:off+3]=b'\xcd'+labels['shim'].to_bytes(2,'little')
 driver[0xcb:0xce]=b'\xc3'+labels['write_candidate'].to_bytes(2,'little')
 src=src+'\npad $b000\n'+ '\n'.join('db '+','.join(str(v) for v in driver[j:j+32]) for j in range(0,len(driver),32))+'\n'
 code,labels=assemble(src);assert len(code)<0x4000
 (ROOT/'nemotest.bin').write_bytes(code);(ROOT/'NEMODIAG.trd').write_bytes(trd(code,labels));(ROOT/'symbols.json').write_text(json.dumps(labels,indent=2));(ROOT/'linked.asm').write_text(src)
 (ROOT/'symbols.h').write_text("\n".join(f"#define SYM_{k.upper()} 0x{labels[k]:04x}" for k in ("menuresult","locked","stage","status","uirow","uicol","limitrow","main_end","menu","keywait","matrix_done","matrix_skip","drvsectors","lbalo","lbahi","writepassed","write_candidate","wcommand","wfinish","wp","wb","wn","waitdrq","waitend"))+"\n")
 print('code',len(code),'driver',hashlib.sha256(raw).hexdigest(),'entry',hex(labels['shim']))

