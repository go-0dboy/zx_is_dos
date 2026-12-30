"""Offline shortest path parser. Encode with the existing ZX0 writer."""
from pathlib import Path
import subprocess,tempfile
from pack_opt import pack_opt,encode
from zxpack import unpack

def pack_dp(data,exe):
    result=subprocess.run([exe],input=data,stdout=subprocess.PIPE,check=True)
    tokens=[];p=0
    for line in result.stdout.splitlines():
        k,n,d=line.split();n,d=int(n),int(d)
        assert n>0 and p+n<=len(data)
        if k==b'L':tokens.append(('lit',data[p:p+n]))
        elif k in (b'N',b'R'):
            assert 0<d<=p and all(data[i]==data[i-d] for i in range(p,p+n))
            tokens.append(('new' if k==b'N' else 'repeat',n,d))
        else:raise ValueError(k)
        p+=n
    assert p==len(data)
    packed=encode(tokens);assert unpack(packed,len(data))==data
    return packed

def build_encoder(directory,source='pack-dp.cpp'):
    exe=Path(directory)/Path(source).stem
    subprocess.run(['g++','-O3','-std=c++17',str(Path(__file__).with_name(source)),'-o',str(exe)],check=True)
    return exe

def best_pack(data,exe,beam=None):
    old,_=pack_opt(data)
    new=pack_dp(data,exe)
    candidates=[old,new]
    if beam is not None:candidates.append(pack_dp(data,beam))
    return min(candidates,key=len)
