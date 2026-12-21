"""Experimental read-only menu, shared driver; no new ROM addresses occupied."""
import ast,inspect,json,hashlib,runpy,struct
from pathlib import Path
r=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
base=(r.parent/'stage11/target.rom').read_bytes()
previous=(r.parent/'stage22/split.rom').read_bytes()
old=json.loads((r.parent/'stage22/split-placement.json').read_text())
m=json.loads((r/'placement.json').read_text())
assert sha(base)=='5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93'
assert sha(previous)==old['rom_sha256']
ns=runpy.run_path(str(r.parent/'stage18/assembler.py'));a=inspect.getsource(ns['assemble'])
a=a.replace("elif op=='djnz':b(0x10,n(x)-(origin+len(out)+2))","""elif op in ('jr','djnz'):
    disp=n(y)-(origin+len(out)+2)
    assert not phase or -128<=disp<=127,(line,disp)
    b(0x10 if op=='djnz' else 0x18 if len(a)==1 else 0x20+8*CC[x],disp)""")
exec(a,ns);asm=ns['assemble']
p=r.parent/'stage12/patch-rom.py';q={}
exec(compile(ast.Module(body=[n for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='pack'],type_ignores=[]),str(p),'exec'),q)
start=0x0985
common=(r/'common.lz').read_bytes();scan=(r/'scanner.lz').read_bytes()
bt=q['pack']((r/'browser.bin').read_bytes())
dec=(r.parent/'stage12/loader.asm').read_text().split('unpack:\n',1)[1].split('packed1:')[0]
prefix='''org $0985
    di
    ld sp,$5800
    ld de,$5400
    ld hl,packed_common
    call unpack
    ld de,$4800
    ld hl,packed_scan
    call unpack
    ld hl,$4000
    ld de,$4001
    ld bc,1535
    ld (hl),0
    ldir
    call $4808
after_scan:
    ld de,$4c20
    ld hl,packed_browser
    call unpack
    ld hl,$11eb
    call unpack
    jp $4c20
unpack:
'''+dec
prefix2=prefix+f'packed_common:\n defs {len(common)}\npacked_scan:\n defs {len(scan)}\npacked_browser:\n'
_,sym=asm(prefix2,origin=start)
cap=0x11a3-sym['packed_browser'];i=0;n=1
while i<len(bt) and n+len(bt[i])<=cap:n+=len(bt[i]);i+=1
first=b''.join(bt[:i])+b'\0';second=b''.join(bt[i:])+b'\0'
assert first[:-1]+second==(r/'browser.lz').read_bytes()
assert len(first)>1 and len(second)>1
end1=sym['packed_browser']+len(first);end2=0x11eb+len(second)
assert end1<=0x11a3 and end2<=old['end_exclusive']
def db(b):return '\n'.join(' db '+','.join(map(str,b[i:i+16])) for i in range(0,len(b),16))+'\n'
source=prefix+'packed_common:\n'+db(common)+'packed_scan:\n'+db(scan)+'packed_browser:\n'+db(first)+'pad $11eb\npacked_browser2:\n'+db(second)
full,sym=asm(source,start)
rom=bytearray(base)
rom[0x8000+start:0x8000+end1]=full[:end1-start]
rom[0x91eb:0x8000+end2]=second
rom[0xa885:0xa888]=previous[0xa885:0xa888];rom[0xa778:0xa782]=previous[0xa778:0xa782]
regions=[(start,end1),(0x11eb,end2),(0x2885,0x2888),(0x2778,0x2782)]
assert len(rom)==65536 and all(x==y or 0x8000<=i<0xc000 and any(lo<=i-0x8000<hi for lo,hi in old['regions']) for i,(x,y) in enumerate(zip(base,rom)))
assert rom[:32768]==base[:32768] and rom[49152:]==base[49152:]
(r/'shared.rom').write_bytes(rom);(r/'loader.asm').write_text(source)
defines=dict(LOADER_START=start,LOADER_END=sym['packed_common'],COMMON_START=sym['packed_common'],COMMON_LEN=len(common),COMMON_RAM_LEN=m['common']['size'],SCANNER_START=sym['packed_scan'],SCANNER_LEN=len(scan),SCANNER_RAM_LEN=m['scanner']['size'],BROWSER_START=sym['packed_browser'],BROWSER_FIRST_LEN=len(first),BROWSER2_START=0x11eb,BROWSER2_LEN=len(second),BROWSER_LEN=len(first)+len(second),BROWSER_RAM_LEN=m['browser']['size'],SCAN_RETURN=sym['after_scan'],REGION_START=start,REGION_END=end1,REGION2_START=0x11eb,REGION2_END=end2)
(r/'shared-placement.h').write_text('\n'.join(f'#define {k} {v}' for k,v in defines.items())+'\n')
result={'rom_sha256':sha(rom),'regions':regions,'read_only_storage':end1-start+end2-0x11eb,'loader_bytes':sym['packed_common']-start,'old_storage':old['total_stored'],'defines':defines}
(r/'rom-placement.json').write_text(json.dumps(result,indent=2)+'\n')
print(result)
