"""Lab22: reuse Lab12's verified LZ codec with Lab21's actual overlays; only ROM2."""
from pathlib import Path
import ast,hashlib,inspect,json,runpy,struct,re
r=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x).hexdigest()
base=(r/'../stage11/target.rom').read_bytes()
old=(r/'../stage21/experimental.rom').read_bytes()
assert sha(base)=='5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93'
assert sha(old)=='f3596a094bb5184ffb8d73b940da3267639ef693bc44d4b86c5098794f1345db'
meta=json.loads((r/'../stage21/placement.json').read_text())
scanner=(r/'../stage21/scanner.bin').read_bytes();browser=(r/'../stage21/browser.bin').read_bytes()
assert len(scanner)==3517 and len(browser)==1530 and scanner[1981:]==bytes(1536)
# Verify against exact bytes placed by Lab21.
assert old[0x8640:0x8640+1981]==scanner[:1981] and old[0x8dfd:0x8dfd+1530]==browser
# Reuse exact DP encoder from Lab12, without executing the patch script.
p=r/'../stage12/patch-rom.py';t=ast.parse(p.read_text());ns={}
exec(compile(ast.Module(body=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name=='pack'],type_ignores=[]),str(p),'exec'),ns)
def pack(x):return b''.join(ns['pack'](x))+b'\0'
sc=pack(scanner[:1981]);br=pack(browser)
def decode(data):
 i=0;out=bytearray()
 while True:
  t=data[i];i+=1
  if not t:assert i==len(data);return bytes(out)
  if t<128:out.extend(data[i:i+t]);i+=t
  else:
   dist=((t&7)<<8)|data[i];i+=1
   assert 0<dist<=len(out)
   for _ in range(((t>>3)&15)+3):out.append(out[-dist])
assert decode(sc)==scanner[:1981] and decode(br)==browser
# Start at actual JP target #0985, preserve the serial/bridge block #0600..#0984.
start=0x0985
a=runpy.run_path(str(r/'../stage18/assembler.py'));src=inspect.getsource(a['assemble'])
src=src.replace("elif op=='djnz':b(0x10,n(x)-(origin+len(out)+2))","""elif op in ('jr','djnz'):
    disp=n(y)-(origin+len(out)+2)
    assert not phase or -128<=disp<=127,(line,disp)
    b(0x10 if op=='djnz' else 0x18 if len(a)==1 else 0x20+8*CC[x],disp)""")
exec(src,a);asm=a['assemble']
dec=(r/'../stage12/loader.asm').read_text().split('unpack:\n',1)[1].split('packed1:')[0]
root=meta['scanner_symbols']['root_buf']
prefix=f'''org ${start:04x}
    di
    ld sp,$5800
    ld de,$4800
    ld hl,packed_scan
    call unpack
    ld hl,${root:04x}
    ld de,${root+1:04x}
    ld bc,1535
    ld (hl),0
    ldir
    call $4808
after_scan:
    ld de,$4c20
    ld hl,packed_browser
    call unpack
    jp $4c20
unpack:
'''+dec
# First pass determines loader length; second pass resolves exact stream labels.
source=prefix+'packed_scan:\n    defs '+str(len(sc))+'\npacked_browser:\n    defs '+str(len(br))+'\n'
assembled,sym=asm(source,origin=start)
loader=assembled[:sym['packed_scan']-start]
rom=bytearray(base);end=start+len(loader)+len(sc)+len(br)
assert end<=0x1700
rom[0x8000+start:0x8000+end]=loader+sc+br
rom[0xa885:0xa888]=b'\xc3'+struct.pack('<H',start);rom[0xa778:0xa782]=old[0xa778:0xa782]
regions=[(start,end),(0x2885,0x2888),(0x2778,0x2782)]
assert all(0x8000<=i<0xc000 and any(l<=i-0x8000<h for l,h in regions) for i,(x,y) in enumerate(zip(base,rom)) if x!=y)
assert rom[0x8600:0x8000+start]==base[0x8600:0x8000+start]
with (r/'packed.rom').open('xb') as f:f.write(rom)
(r/'packed-loader.asm').write_text(prefix+'packed_scan:\n'+'\n'.join('    db '+','.join(str(x) for x in sc[i:i+16]) for i in range(0,len(sc),16))+'\npacked_browser:\n'+'\n'.join('    db '+','.join(str(x) for x in br[i:i+16]) for i in range(0,len(br),16))+'\n')
full,sym2=asm((r/'packed-loader.asm').read_text(),origin=start);assert full==loader+sc+br and sym==sym2
result={'start':start,'end_exclusive':end,'loader_bytes':len(loader),'scanner_stored':len(sc),'browser_stored':len(br),'total_stored':end-start,'window_bytes':4352,'untouched_window_bytes':4352-(end-start),'net_saved_vs_Lab21':3556-(end-start),'rom_sha256':sha(rom),'regions':regions,'original_bank_hashes':[sha(base[i:i+16384]) for i in range(0,65536,16384)],'packed_bank_hashes':[sha(rom[i:i+16384]) for i in range(0,65536,16384)],'loader_symbols':sym}
(r/'packed-placement.json').write_text(json.dumps(result,indent=2)+'\n')
(r/'packed-placement.h').write_text('\n'.join(f'#define {k} {v}' for k,v in dict(LOADER_START=start,LOADER_END=sym['packed_scan'],SCANNER_START=sym['packed_scan'],SCANNER_LEN=len(sc),SCANNER_RAM_LEN=3517,BROWSER_START=sym['packed_browser'],BROWSER_LEN=len(br),BROWSER_RAM_LEN=len(browser),SCAN_RETURN=sym['after_scan'],REGION_START=start,REGION_END=end).items())+'\n')
print(json.dumps(result,indent=2))
