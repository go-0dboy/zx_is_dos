"""Bank6 execution from fixed ROM2: existing MFS scanner, not a new interface."""
from pathlib import Path
import hashlib,inspect,json,runpy,re,struct
r=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
base=(r.parent/'stage11/target.rom').read_bytes();old=(r.parent/'stage24/shared.rom').read_bytes()
meta=json.loads((r.parent/'stage24/rom-placement.json').read_text())
assert sha(base)=='5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93' and sha(old)==meta['rom_sha256']
ns=runpy.run_path(str(r.parent/'stage18/assembler.py'));a=inspect.getsource(ns['assemble'])
a=a.replace("elif op=='djnz':b(0x10,n(x)-(origin+len(out)+2))","""elif op in ('jr','djnz'):
    disp=n(y)-(origin+len(out)+2)
    assert not phase or -128<=disp<=127,(line,disp)
    b(0x10 if op=='djnz' else 0x18 if len(a)==1 else 0x20+8*CC[x],disp)""")
exec(a,ns);asm=ns['assemble']
s=(r.parent/'stage24/scanner.asm').read_text()
mapping={'$4800':'$c000','$5400':'$d800','$5800':'$fff0','$4000':'$d000','$4400':'$d400','$5600':'$da00','$5601':'$da01','$5610':'$da10'}
def fix(m):
    v=m.group(0).lower()
    assert v in mapping or v=='$4155',v
    return mapping.get(v,v)
s=re.sub(r'\$[456][0-9a-fA-F]{3}\b',fix,s)
full,sym=asm(s,origin=0xc000)
scan=full[:sym['local_end']-0xc000];common=full[0xd800-0xc000:]
assert sym['api_scan']==0xc008 and len(scan)==1540 and len(common)==476
(r/'scanner.asm').write_text(s);(r/'scanner.bin').write_bytes(scan);(r/'common.bin').write_bytes(common)
# Use only the formerly changed region. Pick bank6 (not bank2/5 fixed or bank7 menu).
# No bit5 extended/lock dependency; this is a test workspace, not declared free.
prefix='''org $0985
    di
    ld bc,$7ffd
    ld a,6
    out (c),a
    ld sp,$fff0
    ld hl,scanner_data
    ld de,$c000
    ld bc,1540
    ldir
    ld hl,common_data
    ld de,$d800
    ld bc,476
    ldir
    ld hl,$d000
    ld de,$d001
    ld bc,1535
    ld (hl),0
    ldir
    call $c008
after_scan:
    ; execute paging code from fixed ROM2, never from switchable page
    ld sp,$5bff
    ld bc,$7ffd
    ld a,7
    out (c),a
    jp $281c
'''
def db(x):return '\n'.join(' db '+','.join(map(str,x[i:i+16])) for i in range(0,len(x),16))+'\n'
code=prefix+'scanner_data:\n'+db(scan)+'pad $11eb\ncommon_data:\n'+db(common)
lb,syms=asm(code,origin=0x985);end=syms['scanner_data']+len(scan);end2=0x11eb+len(common)
assert end<=meta['regions'][0][1] and end2<=meta['regions'][1][1] and syms['common_data']==0x11eb
rom=bytearray(base)
rom[0x8985:0x8000+end]=lb[:end-0x985]
rom[0x91eb:0x8000+end2]=lb[0x11eb-0x985:]
rom[0xa885:0xa888]=old[0xa885:0xa888];rom[0xa778:0xa782]=old[0xa778:0xa782]
assert all(x==y or 0x8000<=i<0xc000 and any(lo<=i-0x8000<hi for lo,hi in meta['regions']) for i,(x,y) in enumerate(zip(base,rom)))
assert rom[:32768]==base[:32768] and rom[49152:]==base[49152:]
(r/'bank-test.rom').write_bytes(rom);(r/'loader.asm').write_text(code)
m={'rom_sha256':sha(rom),'origin':0x985,'end_exclusive':end,'stored_bytes':end-0x985+end2-0x11eb,'loader_bytes':syms['scanner_data']-0x985,'bank':6,'scanner_bytes':len(scan),'common_bytes':len(common),'after_scan':syms['after_scan'],'regions':[[0x985,end],[0x11eb,end2],[0x2885,0x2888],[0x2778,0x2782]]}
(r/'placement.json').write_text(json.dumps(m,indent=2)+'\n')
(r/'bank-placement.h').write_text(f'#define AFTER_BANK_SCAN {syms["after_scan"]}\n')
print(m)
