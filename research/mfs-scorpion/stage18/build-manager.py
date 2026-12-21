"""Build read-only callable scanner from the resident's exact MFS parser."""
from pathlib import Path
import runpy,inspect,re,json
r=Path(__file__).resolve().parent
s=(r/'lba-driver.asm').read_text()
s=s[s.index('scan:\n'):];s=s[:s.index('    ; Construct compatibility geometry:')]+'''    ld a,$a5
    ld (scan_state),a
    or a
    ret
'''+s[s.index('scan_bad:\n'):]
# Normal policy only; no blank maintenance exposure.
s=s[:s.index('    ld a,(part_type)\n',s.index('    call volume_ready\n'))]+'''    jp skip_volume
'''+s[s.index('ready_volume:\n'):]
s=s[:s.index('blank_volume:\n')]+s[s.index('root_name:\n'):]
s=s.replace('    LD A,$EC\n    JR ata_command\nata_write:\n    LD A,$30\n','    LD A,$EC\n')
s=s.replace('    LD A,(ata_cmd)\n    CP $30\n    JR Z,ata_write_transfer\n','')
s=s[:s.index('ata_write_transfer:\n')]+s[s.index('ata_complete_setup:\n'):]
# A callable API with no dependency on iS-DOS or ROM service calls.
prefix='''org $8000
; Test entry only. Menu caller uses api_scan with its own safe stack, DI.
test_entry:
    di
    ld sp,$bff0
    call api_scan
    halt
api_scan:
    call scan
    push af
    ld hl,$9000
    ld de,$9001
    ld bc,79
    ld (hl),0
    ldir
    ld a,(scan_state)
    ld ($9000),a
    cp $a5
    jr nz,api_done
    ld a,(skipped)
    ld ($9001),a
    ld hl,device_map
    ld de,$9010
    ld bc,64
    ldir
api_done:
    pop af
    ret
'''
s=prefix+s
s=re.sub(r'^([A-Za-z_][A-Za-z_0-9]*:)\s+([^\n]+)$',r'\1\n    \2',s,flags=re.M)
ns=runpy.run_path(str(r/'assembler.py'));src=inspect.getsource(ns['assemble'])
src=src.replace("elif op=='djnz':b(0x10,n(x)-(origin+len(out)+2))","""elif op in ('jr','djnz'):
    disp=n(y)-(origin+len(out)+2)
    assert not phase or -128<=disp<=127,(line,disp)
    b(0x10 if op=='djnz' else 0x18 if len(a)==1 else 0x20+8*CC[x],disp)""")
exec(src,ns)
b,sym=ns['assemble'](s,origin=0x8000)
assert len(b)<=4096
(r/'manager.asm').write_text(s);(r/'manager.bin').write_bytes(b);(r/'manager-symbols.json').write_text(json.dumps(sym,indent=2))
print('manager bytes',len(b),'api_scan',hex(sym['api_scan']),'end',hex(sym['resident_end']))
