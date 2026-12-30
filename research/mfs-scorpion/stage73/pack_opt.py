"""Deterministic offline alternatives to the existing ZX0 greedy parser.
Same bitstream grammar; independently unpack every candidate."""
from collections import defaultdict
from bisect import bisect_left
from zxpack import Bits,gsize,pack,unpack

def encode(tokens):
 w=Bits()
 for i,token in enumerate(tokens):
  kind=token[0]
  if i:w.bit(kind=='new')
  if kind=='lit':w.gamma(len(token[1]));w.out.extend(token[1])
  elif kind=='repeat':w.gamma(token[1])
  else:
   n,d=token[1:];w.gamma((d-1)//128+1,True);w.byte(((-d)&127)*2+(n==2));w.gamma(n-1,skip_first=True)
 w.bit(1);w.gamma(256,True)
 return bytes(w.out)

def alternatives(data):
 n=len(data);index=defaultdict(list)
 for p in range(n-1):index[data[p:p+2]].append(p)
 def best(p,prev,literal,threshold):
  if not p or p+1>=n:return None
  li=index[data[p:p+2]];i=bisect_left(li,p);choice=None
  for j in range(i-1,-1,-1):
   dist=p-li[j]
   if dist>32640:break
   size=2
   while p+size<n and data[p+size]==data[p+size-dist]:size+=1
   repeat=dist==prev and literal
   cost=1+gsize(size) if repeat else 1+gsize((dist-1)//128+1)+8+gsize(size-1)-1
   gain=size*8-cost
   if gain>threshold and (choice is None or gain>choice[0]):choice=(gain,size,dist,repeat)
   if size==n-p and repeat:break
  return choice
 for threshold,lazy in ((0,1),(3,1),(6,1),(9,1),(3,2),(6,2),(9,2),(12,2),(6,0),(12,0)):
  p=0;prev=1;lit=bytearray();tokens=[]
  while p<n:
   b=best(p,prev,bool(lit),threshold)
   if b is not None:
    for k in range(1,lazy+1):
     if p+k>=n:break
     q=best(p+k,prev,True,threshold)
     if q and q[0]>b[0]+(k-1)*2:
      b=None;break
   if b is None:lit.append(data[p]);p+=1;continue
   if lit:tokens.append(('lit',bytes(lit)));lit.clear()
   _,size,dist,repeat=b;tokens.append(('repeat' if repeat else 'new',size,dist));prev=dist;p+=size
  if lit:tokens.append(('lit',bytes(lit)))
  out=encode(tokens);assert unpack(out,n)==data
  yield (threshold,lazy),out

def pack_opt(data):
 orig=pack(data);assert unpack(orig,len(data))==data
 best=orig;choice='greedy'
 for method,out in alternatives(data):
  if len(out)<len(best):best=out;choice=method
 return best,choice

if __name__=='__main__':
 import sys
 from pathlib import Path
 raw=Path(sys.argv[1]).read_bytes();x,m=pack_opt(raw);print(len(raw),len(pack(raw)),len(x),m)
