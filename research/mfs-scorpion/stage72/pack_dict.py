"""ZX0 compression using a previously decoded, immutable lower-address dictionary."""
from subprocess import run
from pack_opt import encode
def unpack_dict(data,limit,prefix,gap):
    """Decode with explicit allowed prefix and inaccessible gap; no guessed bytes."""
    out=bytearray(prefix)+bytearray(gap)
    start=len(out);p=mask=bits=0;distance=1;refs=0
    def byte():
        nonlocal p
        assert p<len(data)
        x=data[p];p+=1;return x
    def bit():
        nonlocal bits,mask
        if not mask:bits=byte();mask=128
        x=bool(bits&mask);mask>>=1;return x
    def gamma(invert=False,first=None):
        n=1;v=bit() if first is None else first
        while not v:
            n=n*2+(bit()^invert);assert n<=65536
            v=bit()
        return n
    def match(n):
        nonlocal refs
        assert 0<distance<=len(out) and len(out)+n<=start+limit
        for _ in range(n):
            source=len(out)-distance
            assert source<len(prefix) or source>=start, f'unknown source {source:x}'
            refs+=source<len(prefix)
            out.append(out[source])
    literal=True
    while True:
        if literal:
            n=gamma();assert len(out)+n<=start+limit
            out.extend(byte() for _ in range(n))
            if not bit():match(gamma())
            else:literal=False
        if not literal:
            g=gamma(True)
            if g==256:
                assert p==len(data) and len(out)==start+limit
                return bytes(out[start:]),refs
            assert g<256
            v=byte();distance=(g-1)*128+128-(v>>1)
            match(gamma(first=bool(v&1))+1)
        literal=not bit()
def pack_dict(data,prefix,gap,exe):
    src=prefix+bytes(gap)+data;start=len(prefix)+gap;p=start;tokens=[]
    q=run([exe,str(len(prefix)),str(start)],input=src,stdout=-1,check=True)
    for line in q.stdout.splitlines():
        k,n,d=line.split();n=int(n);d=int(d)
        assert n>0 and p+n<=len(src)
        if k==b'L':tokens.append(('lit',src[p:p+n]))
        else:
            assert k in (b'N',b'R') and 0<d<=p
            assert all((i-d<len(prefix) or i-d>=start) and src[i]==src[i-d] for i in range(p,p+n))
            tokens.append(('new' if k==b'N' else 'repeat',n,d))
        p+=n
    assert p==len(src)
    packed=encode(tokens);decoded,refs=unpack_dict(packed,len(data),prefix,gap)
    assert decoded==data
    return packed,refs
