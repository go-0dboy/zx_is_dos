from pathlib import Path
import struct,re
ROOT=Path(__file__).parent
# Small two-pass assembler for the subset used in this test. Source is standard Z80 ASM.
R={'b':0,'c':1,'d':2,'e':3,'h':4,'l':5,'(hl)':6,'a':7}; P={'bc':0,'de':1,'hl':2,'sp':3}; CC={'nz':0,'z':1,'nc':2,'c':3}
def assemble(src,origin=0x8000,externals=None):
 labels=dict(externals or {})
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
    if not phase:
     assert line[:-1] not in labels, ("duplicate symbol",line)
     labels[line[:-1]]=origin+len(out)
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
   elif op in ('jr','djnz'):
    disp=n(y)-(origin+len(out)+2)
    assert not phase or -128<=disp<=127,(line,disp)
    b(0x10 if op=='djnz' else 0x18 if len(a)==1 else 0x20+8*CC[x],disp)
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
