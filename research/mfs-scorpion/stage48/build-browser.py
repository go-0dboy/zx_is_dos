"""Extend Lab46 UI with Scorpion-style compact delete; reuse manager and browser."""
from pathlib import Path
r=Path(__file__).resolve().parent
s=(r.parent/'stage46/build-browser.py').read_text()
# Patch the inner generator, leaving earlier stages unchanged.
old="s=(r.parent/'stage43/build-browser.py').read_text()"
# The actual text replacements are injected as Python statements into Lab43.
patch=r"""
old='''    ; Removing a non-last record would make a hole and violate the current
    ; append-only allocator. Preserve payload; never silently reclaim it.
    ld de,16
    add hl,de
    ld a,(hl)
    or a
    jp nz,error_selection
'''
assert cs.count(old)==1
cs=cs.replace(old,'')
old='''manage_remove:
    ld b,16
manage_clear:
    ld (hl),0
    inc hl
    djnz manage_clear
publish_root:
'''
new='''manage_remove:
    ; Copy subsequent descriptors left by one, then clear last slot.
    ; Source/dest overlap with source higher: LDIR is safe.
    ; If slot32 was occupied and selected slot<32, both sectors changed.
    xor a
    ld (compact_cross),a
    ld a,h
    cp $4a
    jr nc,compact_shift
    ld a,($4a00)
    or a
    jr z,compact_shift
    inc a
    ld (compact_cross),a
compact_shift:
    ld de,$4be0
    or a
    sbc hl,de
    jr z,compact_clear
    ; BC = last descriptor address minus selected address.
    ex de,hl
    ld hl,0
    or a
    sbc hl,de
    ld b,h
    ld c,l
    ld hl,(new_ptr)
    ex de,hl
    ld hl,16
    add hl,de
    ldir
compact_clear:
    ld hl,$4be0
    ld b,16
compact_zero:
    ld (hl),0
    inc hl
    djnz compact_zero
    ; First sector before second: interruption may duplicate boundary
    ; descriptor, but does not intentionally drop the surviving record.
    ld a,(compact_cross)
    or a
    jr z,publish_root
    ld hl,(root_lba)
    ld de,(root_lba+2)
    ld bc,$4800
    call write_verified
    ld hl,$4a00
    ld (new_ptr),hl
publish_root:
'''
assert cs.count(old)==1
cs=cs.replace(old,new)
cs=cs.replace('root_lba:\n','compact_cross:\n    db 0\nroot_lba:\n',1)
"""
# Insert patch before assemble, replace title and confirmation string.
# r stays stage48 in the nested generator.
insert=old+"\npatch="+repr(patch)+"\ns=s.replace(\"# Return stub at fixed #a800. creator bytes copied into #4000 by UI.\",patch+\"\\n# Return stub at fixed #a800. creator bytes copied into #4000 by UI.\")\ns=s.replace('D DELETE LAST X CANCEL','D DELETE X CANCEL').replace('Y CREATE / Q CANCEL','Y CONFIRM / Q CANCEL')\n"
assert s.count(old)==1
s=s.replace(old,insert)
exec(compile(s,str(r.parent/'stage46/build-browser.py'),'exec'))
