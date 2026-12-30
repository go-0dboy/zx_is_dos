"""Encoder for the existing 68-byte interlaced-Elias decoder at #DC10.
No new binary decoder required. New-offset and last-offset match forms supported.
Greedy parse with exact token cost, not a claim of optimal ZX0 compression.
"""
from collections import defaultdict

class Bits:
    def __init__(self):
        self.out=bytearray(); self.mask=0; self.pos=0
    def bit(self,v):
        if not self.mask:
            self.pos=len(self.out);self.out.append(0);self.mask=128
        if v:self.out[self.pos]|=self.mask
        self.mask>>=1
    def byte(self,v):
        self.out.append(v)
    def gamma(self,v,invert=False,skip_first=False):
        assert v>=1
        bits=bin(v)[3:]
        for i,b in enumerate(bits):
            if not (i==0 and skip_first):self.bit(0)
            self.bit((b=='1')^invert)
        if not (skip_first and not bits):self.bit(1)

def gsize(v):return 2*v.bit_length()-1

def pack(data):
    assert data
    d=defaultdict(list);tokens=[];lit=bytearray();prev=1
    def index(p):
        if p+2<len(data):d[data[p:p+2]].append(p)
    p=0
    while p<len(data):
        # The stream starts with a positive literal length.
        best=None
        if p and p+2<=len(data):
            for j in reversed(d[data[p:p+2]]):
                dist=p-j
                if dist>32640:break
                size=2
                while p+size<len(data) and data[p+size]==data[j+size]:size+=1
                repeat=dist==prev and bool(lit)
                if repeat:cost=1+gsize(size)
                else:cost=1+gsize((dist-1)//128+1)+8+gsize(size-1)-1
                gain=size*8-cost
                if gain>0 and (best is None or gain>best[0]):best=(gain,size,dist,repeat)
                if size==len(data)-p and repeat:break
        if best is None:
            lit.append(data[p]);index(p);p+=1;continue
        if lit:tokens.append(('lit',bytes(lit)));lit.clear()
        _,size,dist,repeat=best
        tokens.append(('repeat' if repeat else 'new',size,dist));prev=dist
        for k in range(p,p+size):index(k)
        p+=size
    if lit:tokens.append(('lit',bytes(lit)))
    assert tokens[0][0]=='lit'
    w=Bits()
    for i,token in enumerate(tokens):
        kind=token[0]
        if i:w.bit(kind=='new') # after a literal: repeat/new; after match: literal/new
        if kind=='lit':
            w.gamma(len(token[1]));w.out.extend(token[1])
        elif kind=='repeat':
            w.gamma(token[1])
        else:
            size,dist=token[1:];w.gamma((dist-1)//128+1,True)
            w.byte(((-dist)&127)*2+(size==2))
            w.gamma(size-1,skip_first=True)
    w.bit(1);w.gamma(256,True)
    return bytes(w.out)

def unpack(data,limit):
    """Independent bounds-checked decoder for build verification."""
    p=0;mask=0;bits=0;out=bytearray();distance=1
    def byte():
        nonlocal p
        assert p<len(data)
        v=data[p];p+=1;return v
    def bit():
        nonlocal bits,mask
        if not mask:bits=byte();mask=128
        v=bool(bits&mask);mask>>=1;return v
    def gamma(invert=False, first=None):
        n=1;v=bit() if first is None else first
        while not v:
            n=n*2+(bit()^invert)
            assert n<=65536
            v=bit()
        return n
    def match(n):
        assert 0<distance<=len(out) and len(out)+n<=limit
        for _ in range(n):out.append(out[-distance])
    literal=True
    while True:
        if literal:
            n=gamma();assert len(out)+n<=limit
            out.extend(byte() for _ in range(n))
            if not bit():match(gamma())
            else:literal=False
        if not literal:
            g=gamma(True)
            if g==256:
                assert p==len(data) and len(out)==limit
                return bytes(out)
            assert g<256
            v=byte();distance=(g-1)*128+128-(v>>1)
            match(gamma(first=bool(v&1))+1)
        literal=not bit()
