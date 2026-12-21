"""Lab21: only ROM2 changes; two screen-RAM overlays, no storage in FATALLx/TR-DOS."""
from pathlib import Path
import hashlib,runpy,inspect,re,json,struct
r=Path(__file__).resolve().parent
def sha(v):return hashlib.sha256(v).hexdigest()
base=(r/'../stage11/target.rom').read_bytes()
assert len(base)==65536 and sha(base)=='5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93'
assert sha((r/'../stage18/manager.bin').read_bytes())=='0a5258cbaaae5c668468fc73a46950c08908817ba156838cfe45a1ed471f2774'
assert sha((r/'../stage12/probe.bin').read_bytes())=='ab92b874a117804822d49ad325c5517f7304bcf98197b8cb8a3f68a3616a9a4a'
# Reuse Lab18 assembler; require origin and checked relative displacements.
ns=runpy.run_path(str(r/'../stage18/assembler.py'));src=inspect.getsource(ns['assemble'])
src=src.replace("elif op=='djnz':b(0x10,n(x)-(origin+len(out)+2))","""elif op in ('jr','djnz'):
    disp=n(y)-(origin+len(out)+2)
    assert not phase or -128<=disp<=127,(line,disp)
    b(0x10 if op=='djnz' else 0x18 if len(a)==1 else 0x20+8*CC[x],disp)""")
exec(src,ns);assemble=ns['assemble']
old=(r/'../stage18/manager.asm').read_text()
rebuild,sym0=assemble(old,origin=0x8000);assert rebuild==(r/'../stage18/manager.bin').read_bytes()
scan=old.replace('org $8000','org $4800').replace('$9000','$5600').replace('$9001','$5601').replace('$9010','$5610')
# Test entry isn't used; loader calls API directly. Set unused test stack to screen stack as well.
scan=scan.replace('$bff0','$5800')
scanner,ss=assemble(scan,origin=0x4800)
assert len(scanner)==3517 and ss['api_scan']==0x4808
cut=ss['root_buf']-0x4800
assert cut==1981 and scanner[cut:]==bytes(1536)
assert ss['resident_end']==0x55bd
(r/'scanner.asm').write_text(scan);(r/'scanner.bin').write_bytes(scanner)
# Current Lab12 read-only browser, with actual Lab18 scan result in first line.
browser=(r/'../stage12/probe-linked.asm').read_text()
orig,bs0=assemble(browser,origin=0x4c20);assert orig==(r/'../stage12/probe.bin').read_bytes()
needle='    call hex8\n    ld hl,columns'
assert browser.count(needle)==1
browser=browser.replace(needle,'''    call hex8
    ld hl,scan_label
    call puts
    ld a,($5600)
    call hex8
    ld hl,columns''')
browser=browser.replace('columns:\n','scan_label:\n    db 32,73,83,58,0\ncolumns:\n',1)
bb,bs=assemble(browser,origin=0x4c20)
assert 0x4c20+len(bb)<=0x5600
(r/'browser.asm').write_text(browser);(r/'browser.bin').write_bytes(bb)
# Loader stays in ROM2. ATA scan doesn't need ROM48; the browser switches it on in RAM.
loader_addr=0x600; scan_addr=0x640; browser_addr=scan_addr+cut
loader=f'''org $0600
    di
    ld sp,$5800
    ld hl,${scan_addr:04x}
    ld de,$4800
    ld bc,{cut}
    ldir
    ld hl,${ss['root_buf']:04x}
    ld de,${ss['root_buf']+1:04x}
    ld bc,1535
    ld (hl),0
    ldir
    call $4808
after_scan:
    ld hl,${browser_addr:04x}
    ld de,$4c20
    ld bc,{len(bb)}
    ldir
    jp $4c20
'''
lb,ls=assemble(loader,origin=loader_addr)
assert len(lb)<=scan_addr-loader_addr and browser_addr+len(bb)<=0x1700
(r/'loader.asm').write_text(loader)
rom=bytearray(base)
def put(a,v):rom[0x8000+a:0x8000+a+len(v)]=v
put(loader_addr,lb);put(scan_addr,scanner[:cut]);put(browser_addr,bb)
put(0x2885,b'\xc3'+struct.pack('<H',loader_addr))
assert base[0xa778:0xa782]==b'Calculato\xf2'
put(0x2778,b'HDD MFS  '+bytes([0xa0]))
# Check exact changed regions and whole non-ROM2 pages.
regions=[(loader_addr,loader_addr+len(lb)),(scan_addr,scan_addr+cut),(browser_addr,browser_addr+len(bb)),(0x2885,0x2888),(0x2778,0x2782)]
assert all(0x8000<=i<0xc000 and any(a<=i-0x8000<b for a,b in regions) for i,(a,b) in enumerate(zip(base,rom)) if a!=b)
with (r/'experimental.rom').open('xb') as f:f.write(rom)
meta={'base_sha256':sha(base),'experimental_sha256':sha(rom),'bank_sha256':[sha(rom[i:i+16384]) for i in range(0,65536,16384)],'original_bank_sha256':[sha(base[i:i+16384]) for i in range(0,65536,16384)],'scanner_ram_bytes':len(scanner),'scanner_rom_bytes':cut,'recreated_zero_buffers':1536,'browser_bytes':len(bb),'loader_bytes':len(lb),'rom_region_bytes':0x1100,'region_used':len(lb)+cut+len(bb),'region_unused':0x1100-len(lb)-cut-len(bb),'regions':regions,'scanner_rom_start':scan_addr,'browser_rom_start':browser_addr,'scanner_ram_entry':ss['api_scan'],'scan_return':ls['after_scan'],'loader_start':loader_addr,'loader_end':loader_addr+len(lb),'scanner_symbols':ss,'browser_symbols':bs}
(r/'placement.json').write_text(json.dumps(meta,indent=2)+'\n')
(r/'placement.h').write_text('\n'.join(f'#define {k} {v}' for k,v in dict(LOADER_START=loader_addr,LOADER_END=loader_addr+len(lb),SCANNER_START=scan_addr,SCANNER_LEN=cut,SCANNER_RAM_LEN=len(scanner),BROWSER_START=browser_addr,BROWSER_LEN=len(bb),SCAN_RETURN=ls['after_scan']).items())+'\n')
print(json.dumps({k:v for k,v in meta.items() if not k.endswith('symbols')},indent=2))
