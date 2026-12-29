/* Host-side bounded verifier. Guest uses original #DC10 decoder, not this code. */
typedef struct {const unsigned char *s; unsigned size,p,mask,bits;} BitReader;
static unsigned get_byte(BitReader *r){assert(r->p<r->size);return r->s[r->p++];}
static unsigned get_bit(BitReader *r){
 if(!r->mask){r->bits=get_byte(r);r->mask=128;}
 unsigned v=!!(r->bits&r->mask);r->mask>>=1;return v;
}
static unsigned zx_gamma(BitReader *r,unsigned inv,unsigned first){
 unsigned n=1,v=first==2?get_bit(r):first;
 while(!v){n=n*2+(get_bit(r)^inv);assert(n<=65536);v=get_bit(r);}return n;
}
static void match_bytes(unsigned char *out,unsigned *n,unsigned max,unsigned dist,unsigned len){
 assert(dist&&dist<=*n&&len<=max-*n);
 while(len--){out[*n]=out[*n-dist];++*n;}
}
static void unpack_chunk(const Chunk *b,const unsigned char *src,unsigned char *out){
 unsigned n=0,i=0;
 if(!b->packed){assert(b->size==b->stored);memcpy(out,src,b->size);return;}
 if(b->packed==1){
  while(i<b->stored){
   unsigned t=src[i++];if(!t){assert(i==b->stored);break;}
   if(t<128){assert(i+t<=b->stored&&n+t<=b->size);memcpy(out+n,src+i,t);i+=t;n+=t;}
   else{assert(i<b->stored);unsigned d=((t&7)<<8)|src[i++],len=((t>>3)&15)+3;match_bytes(out,&n,b->size,d,len);}
  }
  assert(n==b->size);return;
 }
 assert(b->packed==2);
 BitReader r={src,b->stored,0,0,0};unsigned distance=1,literal=1;
 for(;;){
  if(literal){
   unsigned len=zx_gamma(&r,0,2);assert(len<=b->size-n);
   while(len--)out[n++]=get_byte(&r);
   if(!get_bit(&r))match_bytes(out,&n,b->size,distance,zx_gamma(&r,0,2));
   else literal=0;
  }
  if(!literal){
   unsigned g=zx_gamma(&r,1,2);
   if(g==256){assert(r.p==b->stored&&n==b->size);return;}
   assert(g<256);unsigned v=get_byte(&r);
   distance=(g-1)*128+128-(v>>1);
   match_bytes(out,&n,b->size,distance,zx_gamma(&r,0,v&1)+1);
  }
  literal=!get_bit(&r);
 }
}
