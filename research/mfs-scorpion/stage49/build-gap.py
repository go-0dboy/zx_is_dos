"""Generate Lab49 creator from byte-verified Lab48 source, preserving prior paths."""
from pathlib import Path
import runpy,inspect,json
r=Path(__file__).resolve().parent
base_source=(r/'base-creator.asm').read_text()
s=base_source
def replace(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
# Explicit type03-only reuse. No reuse on initialization or management.
replace('    ld a,($4702)\n    cp 1\n    jr z,calc_collection', '''    ld a,($4705)
    or a
    jr z,normal_type
    cp 1
    jp nz,error_selection
    ld a,($4716)
    or a
    jp nz,error_selection
    ld a,($4702)
    cp 3
    jp nz,error_selection
normal_type:
    ld a,($4702)
    cp 1
    jr z,calc_collection''')
replace('    call advance_range\n    ld a,($4716)', '''    call find_gap
    call advance_range
    ld a,($4716)''')
replace('    ; New region must be beyond reserved service LBA58; never use earlier gap.','''    ld a,($4705)
    or a
    jr z,append_region
    ld hl,(gap_ptr)
    ld a,h
    or l
    jp z,error_bounds
    ; Single-sector insertion only: avoid a new two-sector partial-update case.
    ld de,(new_ptr)
    ld a,h
    xor d
    bit 1,a
    jp nz,error_selection
    jr use_gap
append_region:
    ; New region must be beyond reserved service LBA58; never use earlier gap.''')
replace('    ld hl,(span_start)\n    ld de,(span_start+2)\n    ld (new_start),hl','''    ld hl,(span_start)
    ld de,(span_start+2)
    ld (new_start),hl''') # anchor validation
replace('    ld ($470e),de\n    ; Conservative:', '''    ld ($470e),de
    jr zero_scan
use_gap:
    ; new_start/end were saved by find_gap; explicit metadata-only allocation.
    ld hl,new_start
    ld de,$4708
    ld bc,8
    ldir
    ld a,($4704)
    cp $59
    jp nz,preflight_only
    ; Require unchanged preview range (not silently choose a different hole).
    ld hl,new_start
    ld de,$4718
    ld b,8
gap_match:
    ld a,(de)
    cp (hl)
    jp nz,error_selection
    inc hl
    inc de
    djnz gap_match
    ; Shift [insertion,empty) up one slot; empty slot and insert same sector.
    ld hl,(new_ptr)
    ld de,(gap_ptr)
    or a
    sbc hl,de
    ld b,h
    ld c,l
    ld hl,(new_ptr)
    dec hl
    push hl
    ld de,16
    add hl,de
    ex de,hl
    pop hl
    db 237,184 ; LDDR
    ld hl,(gap_ptr)
    ld (new_ptr),hl
    jp commit_record
    ; Conservative:''')
replace('    ld (armed),a\n    ; Build root entry','''commit_record:
    ld (armed),a
    ; Build root entry''')
# gap comparison: candidate end = range_lo + request_len; no wrap.
# Existing validated next descriptor start is the end of hole.
replace('local_end:\n','''gap_ptr:
    dw 0
find_gap:
    ld a,($4705)
    or a
    ret z
    ld hl,(gap_ptr)
    ld a,h
    or l
    ret nz
    ld hl,(range_lo+2)
    ld a,h
    or l
    jr nz,gap_min_ok
    ld a,(range_lo+1)
    cp 4
    ret c
gap_min_ok:
    ld hl,(range_lo)
    ld bc,(request_len)
    add hl,bc
    ld (new_end),hl
    ld hl,(range_lo+2)
    ld bc,(request_len+2)
    adc hl,bc
    ret c
    ld (new_end+2),hl
    ld hl,(span_start)
    ld bc,(new_end)
    or a
    sbc hl,bc
    ld hl,(span_start+2)
    ld bc,(new_end+2)
    sbc hl,bc
    ret c
    ld hl,(range_lo)
    ld (new_start),hl
    ld hl,(range_lo+2)
    ld (new_start+2),hl
    ld hl,(scan_ptr)
    ld (gap_ptr),hl
    ret
local_end:
''')
# A confirmed gap path enters commit_record with A no longer guaranteed 59.
replace('    jp commit_record\n','    ld a,$59\n    jp commit_record\n')
# JR range to zero_scan / root branches might exceed.
s=s.replace('    jr use_gap','    jp use_gap').replace('    jr zero_scan','    jp zero_scan')
ns=runpy.run_path(str(r.parent/'stage18/assembler.py'))
a=inspect.getsource(ns['assemble']).replace("elif op=='djnz':b(0x10,n(x)-(origin+len(out)+2))","""elif op in ('jr','djnz'):
    disp=n(y)-(origin+len(out)+2)
    assert not phase or -128<=disp<=127,(line,disp)
    b(0x10 if op=='djnz' else 0x18 if len(a)==1 else 0x20+8*CC[x],disp)""")
exec(a,ns)
old,old_labels=ns['assemble'](base_source,0x4000)
assert old[:old_labels['local_end']-0x4000]==(r.parent/'stage48/chunk-a000.bin').read_bytes()
assert old[0x5400:]==(r.parent/'stage48/chunk-9400.bin').read_bytes()
code,labels=ns['assemble'](s,0x4000)
creator=code[:labels['local_end']-0x4000]
print('creator bytes',len(creator))
assert len(creator)<=0x700
assert code[0x5400:]==(r.parent/'stage48/chunk-9400.bin').read_bytes()
(r/'creator.asm').write_text(s)
(r/'creator.bin').write_bytes(creator)
(r/'symbols.json').write_text(json.dumps(labels,indent=2))
