from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
s=(r.parent/'stage43/boot.c').read_text()
s=s.replace('unsigned address,size,offset;','unsigned address,size,offset,stored,packed;')
old='''   for(unsigned j=0;j<b->size;j++)if(memRd(c->mem,b->address+j)!=trd[4096+b->offset+j]){'''
assert s.count(old)==1
s=s.replace(old,'''   unsigned char expected[16384];unsigned n=0,i=0;
   const unsigned char*src=trd+4096+b->offset;
   if(!b->packed){assert(b->size==b->stored);memcpy(expected,src,b->size);n=b->size;}
   else{
    while(i<b->stored){
     unsigned t=src[i++];if(!t){assert(i==b->stored);break;}
     if(t<128){assert(i+t<=b->stored&&n+t<=b->size);memcpy(expected+n,src+i,t);i+=t;n+=t;}
     else{assert(i<b->stored);unsigned d=((t&7)<<8)|src[i++],len=((t>>3)&15)+3;assert(d&&d<=n&&n+len<=b->size);
      while(len--){expected[n]=expected[n-d];n++;}}
    }
   }
   assert(n==b->size);
   for(unsigned j=0;j<b->size;j++)if(memRd(c->mem,b->address+j)!=expected[j]){''')
(r/'boot.c').write_text(s)
subprocess.run(['bash',str(r/'build-harness.sh')],check=True)
