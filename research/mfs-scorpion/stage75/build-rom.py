"""ROM candidate for Xpeccy only. Patches original user-supplied 512 KiB ROM,
not modified 64 KiB target; never writes the input. No hardware programmer."""
import hashlib, json, struct, sys
from pathlib import Path
r=Path(__file__).resolve().parent
m=r/'manager'
if not m.is_dir():m=r/'../stage54/unified-manager'
sys.path.insert(0,str(m))
from assembler import assemble
sha=lambda b:hashlib.sha256(b).hexdigest()
def patch(source,output,hdd_target=None):
    raw=source.read_bytes()
    if len(raw)!=524288 or sha(raw)!='96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97':
        raise ValueError('unsupported ROM512')
    code,labels=assemble((r/'fdd-rom.asm').read_text(),0x083f)
    assert len(code)==318 and labels['fdd_read_track']==0x083f and labels['fdd_write_track']==0x0927
    entries=b''.join(b'\xc3'+struct.pack('<H',labels[k]) for k in ('fdd_read_track','fdd_write_track'))
    patches=[(0x483f,code),(0x7d88,entries),(0xa12b,b'MFS46VG9')]
    result=bytearray(raw)
    extra_changed=set()
    if hdd_target is not None:
        target=hdd_target.read_bytes()
        if len(target)!=65536 or sha(target)!='5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93':
            raise ValueError('unsupported HDD Boot target64')
        extra_changed={i for i,(a,b) in enumerate(zip(raw,target)) if a!=b}
        assert not extra_changed.intersection(i for p,d in patches for i in range(p,p+len(d)))
        result[:65536]=target
    for pos,data in patches:
        if raw[pos:pos+len(data)]!=b'\xff'*len(data):
            raise ValueError(f'unexpected bytes at {pos:x}')
        result[pos:pos+len(data)]=data
    allowed={i for p,d in patches for i in range(p,p+len(d))}
    changed={i for i,(a,b) in enumerate(zip(raw,result)) if a!=b}
    assert changed<=allowed|extra_changed and extra_changed<=changed and len(changed)>0
    with output.open('xb') as f:f.write(result)
    return {'source_sha256':sha(raw),'candidate_sha256':sha(result),'changed_bytes':len(changed),'hdd_boot_prior_changed_bytes':len(extra_changed),
            'regions':[{'offset':p,'length':len(d),'changed':sum(i in changed for i in range(p,p+len(d)))} for p,d in patches],
            'untouched_banks':[i for i in range(32) if raw[i*16384:(i+1)*16384]==result[i*16384:(i+1)*16384]]}
if __name__=='__main__':
    if not __debug__:raise SystemExit('assertions required')
    if len(sys.argv) not in (3,4):raise SystemExit('Usage: build-rom.py ORIGINAL512.BIN CANDIDATE512.BIN [KNOWN_HDD_BOOT_64.ROM]')
    print(json.dumps(patch(*map(Path,sys.argv[1:])),indent=2))
