"""Build a disposable Lab87 ROM from the exact Lab85-R2 base."""
from pathlib import Path
import hashlib,struct,sys,json,re,itertools,runpy
r=Path(__file__).resolve().parent
p=runpy.run_path(str(r.parent/'stage86/build-lab86.py'))
crc=p['crc'];crc_table=p['crc_table'];assemble=p['assemble'];sha=p['sha']
vars=dict(ata_command=0x8b00,cache_valid=0x8b01,mount_names=0x8b02,chosen_start=0x8b10,chosen_end=0x8b14,range_lo=0x8b18,range_hi=0x8b1c,span_start=0x8b20,span_len=0x8b24,span_end=0x8b28,scan_ptr=0x8b2c,remaining=0x8b2e,found=0x8b2f,empty_seen=0x8b30,entry_type=0x8b31,scan_mode=0x8b32)
def build(src,out):
    assert src.resolve()!=out.resolve()
    raw=src.read_bytes();assert sha(raw)=='a5b1986a40426b1715fdbbc4f07fabdef0b5ed8d1fb260051becf8307f8cf168'
    b=bytearray(raw);base=0x4000
    ram,_=assemble((r/'ide-read.asm').read_text(),0x8a20)
    tab=crc_table()
    extern={**vars,'ram_source':0x3a00,'ram_length':len(ram)}
    srcs={name:(r/(name+'.asm')).read_text() for name in ('mounted-read','validator','scan-table','bounds','read-table','scan-helpers')}
    names={n:set(re.findall(r'^([a-z_][a-z0-9_]*):',s,re.M)) for n,s in srcs.items()}
    placeholders={k:0 for keys in names.values() for k in keys}
    def ext(n,syms):return {**extern,**{k:v for k,v in syms.items() if k not in names[n]}}
    sizes={n:len(assemble(s,0x0af7 if n=='mounted-read' else 0,ext(n,placeholders))[0]) for n,s in srcs.items()}
    print('segment sizes',sizes,'RAM',len(ram),file=sys.stderr)
    # Pack into exact Lab85 FF regions; no other bytes changed.
    windows=[(0x0af7,0x0e00),(0x3a00+len(ram),0x3c30),(0x097d,0x0a01),(0x38b9+len(tab),0x3a00)]
    positions={'mounted-read':windows[0][0]}
    curs=[windows[0][0]+sizes['mounted-read']]+[w[0] for w in windows[1:]]
    rest=list(srcs)[1:]
    def place(i):
        if i==len(rest):return True
        n=rest[i]
        for j in range(len(windows)):
            if curs[j]+sizes[n]<=windows[j][1]:
                positions[n]=curs[j];curs[j]+=sizes[n]
                if place(i+1):return True
                curs[j]-=sizes[n]
        return False
    assert place(0),(sizes,windows)
    syms={}
    for n,s in srcs.items():
        _,labels=assemble(s,positions[n],ext(n,placeholders))
        syms.update({k:labels[k] for k in names[n]})
    def put(addr,expected,new):
        assert b[base+addr:base+addr+len(expected)]==expected and len(new)==len(expected),hex(addr)
        b[base+addr:base+addr+len(new)]=new
    for n,s in srcs.items():
        code,_=assemble(s,positions[n],ext(n,syms));assert len(code)==sizes[n];put(positions[n],b'\xff'*len(code),code)
    put(0x38b9,b'\xff'*len(tab),tab)
    put(0x3a00,b'\xff'*len(ram),ram)
    put(0x3d8e,b'\xff',b'\xc9')
    put(0x289c,b'\x3d\x1e',struct.pack('<H',syms['read_entry']))
    put(0x289f,b'\x4d\x1e',struct.pack('<H',syms['write_entry']))
    assert b[:base]==raw[:base] and b[base+16384:]==raw[base+16384:]
    out.write_bytes(b)
    print(json.dumps(dict(rom_sha256=sha(b),segments={n:dict(address=hex(positions[n]),size=sizes[n]) for n in srcs},ram_size=len(ram),crc_size=len(tab),rom1_windows=[dict(start=hex(a),end=hex(e),free=e-c) for (a,e),c in zip(windows,curs)],hooks={k:hex(syms[k]) for k in ('read_entry','write_entry')}),indent=2))
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
