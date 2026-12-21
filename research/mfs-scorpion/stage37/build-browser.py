"""Extend Dot's Lab36 (read-only) with a candidate MFS layout and metadata sector check."""
from pathlib import Path
r=Path(__file__).resolve().parent
s=(r.parent/'stage36/build-browser.py').read_text()
needle='def db(label,b):return label'
insert=r'''
patch('    ld hl,($4878)\n    ld de,($487a)', '    ld hl,($480c)\n    ld (plan_spt),hl\n    ld hl,($4878)\n    ld de,($487a)')
patch('    ld hl,context_help\n    call puts\n    jp error_release', """    ld a,($4c00)
    cp $e8
    jr nz,plan_done
    call make_plan
    ld a,(plan_status)
    or a
    jr z,show_unavailable
    ld hl,plan_start_title
    call puts
    ld hl,plan_start
    call hex32
    ld hl,plan_len_title
    call puts
    ld hl,plan_len
    call hex32
    ld a,(plan_status)
    cp 1
    ld hl,plan_dirty
    jr nz,show_plan_meta
    ld hl,plan_clean
    jr show_plan_meta
show_unavailable:
    ld hl,plan_unavailable
show_plan_meta:
    call puts
plan_done:
    ld hl,context_help
    call puts
    jp error_release""")
# Rebuild only a candidate, never prepare or execute disk writes.
local+="""
make_plan:
    xor a
    ld (plan_status),a
    ld hl,(plan_spt)
    ld a,h
    or a
    ret nz
    ld a,l
    cp 32
    jr z,known_spt
    cp 63
    ret nz
known_spt:
    ld (plan_start),hl
    ex de,hl
    ld hl,(capacity)
    or a
    sbc hl,de
    ex de,hl
    ld hl,(capacity+2)
    ld bc,0
    sbc hl,bc
    ret c
    ld a,h
    and $f0
    ret nz
    ld (plan_len+2),hl
    ex de,hl
    ld a,h
    and $f8
    ld h,a
    ld l,0
    ld (plan_len),hl
    ld de,(plan_len+2)
    ld a,h
    or l
    or d
    or e
    ret z
    ld hl,2
    call meta_sector
    ret c
    ld hl,58
    call meta_sector
    ret c
    ld hl,(plan_start)
    call meta_sector
    ret c
    ld hl,(plan_start)
    inc hl
    call meta_sector
    ret c
    ld a,1
    ld (plan_status),a
    ret
meta_sector:
    ld de,0
    ld bc,$9600
    call checked_read
    ret c
    ld hl,$9600
    ld bc,512
meta_loop:
    ld a,(hl)
    or a
    jr nz,meta_nonzero
    inc hl
    dec bc
    ld a,b
    or c
    jr nz,meta_loop
    ret
meta_nonzero:
    ld a,2
    ld (plan_status),a
    scf
    ret
plan_spt:
    dw 0
plan_start:
    dw 0
    dw 0
plan_len:
    dw 0
    dw 0
plan_status:
    db 0
"""
local=local.replace('NO WRITES; NOT PROOF OF EMPTY HDD','NO WRITES; DISK MAY HOLD DATA') # strings are generated below
'''
assert s.count(needle)==1
s=s.replace(needle,insert+'\n'+needle)
# Shorten the status text and put the new plan lines into the existing 8-row display.
s=s.replace("b'NO MFS - LBA0 ALL ZERO\\rNO WRITES; NOT PROOF OF EMPTY HDD\\r'","b'NO MFS - LBA0 ALL ZERO\\rDISK MAY HOLD OTHER DATA\\r'")
s=s.replace("    'context_help':b'\\rR RETRY  Q EXIT\\rREAD ONLY'", """    'context_help':b'\\rR RETRY  Q EXIT / READ ONLY',
    'plan_start_title':b'\\rPLAN START: ',
    'plan_len_title':b'\\rPLAN SIZE: ',
    'plan_clean':b'\\r4 META SECTORS ZERO ONLY',
    'plan_dirty':b'\\rMETA NOT EMPTY - STOP',
    'plan_unavailable':b'\\rPLAN UNAVAILABLE'""")
s=s.replace("'error_wait','retry_release','root_empty'", "'error_wait','retry_release','root_empty','plan_status','plan_spt','plan_start','plan_len'")
exec(compile(s,str(r.parent/'stage36/build-browser.py'),'exec'))
