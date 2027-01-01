"""Generate disposable read-only API test ROM from exact Lab85-R2. No ROM shipped."""
from pathlib import Path
import hashlib,struct,sys,json
r=Path(__file__).resolve().parent
sys.path.insert(0,str(r.parent/'stage85/manager'))
from assembler import assemble
sha=lambda b:hashlib.sha256(b).hexdigest()
def crc_table():
    words=[]
    for n in range(129):
        w=n<<8
        for _ in range(8):w=((w<<1)^(0x1021 if w&0x8000 else 0))&0xffff
        words.append(w)
    return struct.pack('<129H',*words)
def crc(data):
    tab=crc_table();d=e=255
    for v in data:
        i=v^e;e=d^tab[i];d=tab[i+1]
    return e|(d<<8)
def build(src,out):
    assert src.resolve()!=out.resolve(), "Never overwrite Lab85-R2"
    raw=src.read_bytes()
    assert sha(raw)=='a5b1986a40426b1715fdbbc4f07fabdef0b5ed8d1fb260051becf8307f8cf168'
    b=bytearray(raw);base=0x4000
    ram,_=assemble((r/'ide-read.asm').read_text(),0x8a20)
    code,labels=assemble((r/'mounted-read.asm').read_text(),0x0af7,{'ram_source':0x3a00,'ram_length':len(ram)})
    assert len(code)<=0x0e00-0x0af7,len(code)
    tab=crc_table();assert len(tab)<=0x3c30-0x38b9
    def put(addr,expected,new):
        assert b[base+addr:base+addr+len(expected)]==expected and len(new)==len(expected),hex(addr)
        b[base+addr:base+addr+len(new)]=new
    put(0x0af7,b'\xff'*len(code),code)
    put(0x38b9,b'\xff'*len(tab),tab)
    assert 0x38b9+len(tab)<=0x3a00 and 0x3a00+len(ram)<0x3c30
    put(0x3a00,b'\xff'*len(ram),ram)
    put(0x3d8e,b'\xff',b'\xc9')
    put(0x289c,b'\x3d\x1e',struct.pack('<H',labels['read_entry']))
    put(0x289f,b'\x4d\x1e',struct.pack('<H',labels['write_entry']))
    assert b[:base]==raw[:base] and b[base+16384:]==raw[base+16384:]
    out.write_bytes(b)
    print(json.dumps(dict(rom_sha256=sha(b),code_size=len(code),crc_table_size=len(tab),ram_driver_size=len(ram),hooks={k:hex(labels[k]) for k in ('read_entry','write_entry')},origin='0AF7',remaining=0x0e00-0x0af7-len(code)),indent=2))
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
