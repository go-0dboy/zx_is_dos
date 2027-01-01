; UI bridge in the retired flat-list renderer, fixed RAM2.
org $8d11
    jp gap_context
    jp record_context
gap_context:
    xor a
    ld (context_kind),a
    jp show_context
record_context:
    ld (context_slot),a
    ld a,($8fe8)
    or a
    jr nz,open_legacy
    ld a,(context_slot)
    call record_ptr
    ld a,(hl)
    and $7f
    cp 3
    jr nz,open_legacy
    ld a,1
    ld (context_kind),a
    jp show_context
open_legacy:
    ld a,(context_slot)
    call map_ptr_record
    call real_page
    jp $8e8f
; real_page requires A and (HL) equal physical slot.
map_ptr_record:
    ld a,(selection)
    call map_ptr
    ld a,(hl)
    ret
choose_gap:
    ; Save chosen range BEFORE retiring the row map. Read-only preflight and
    ; confirmation use existing creator mode3, which revalidates both endpoints.
    ld a,(selection)
    call gap_start_ptr
    ld de,context_range
    ld bc,4
    ldir
    ld a,(selection)
    call map_ptr
    inc hl
    ld c,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld hl,(context_range)
    add hl,bc
    ld (context_range+4),hl
    ld hl,(context_range+2)
    adc hl,de
    ld (context_range+6),hl
    call $ade6
    xor a
    ld ($aa3d),a
    ld a,3
    ld ($ae24),a
    ld hl,context_range
    ld de,$8204
    ld bc,8
    ldir
    ld a,(context_choice)
    or a
    jp z,$a837
    jp $a82d
choose_record:
    call $ade6
    ld a,(context_choice)
    or a
    ld a,2
    jr z,operation
    ld a,4
operation:
    ld ($aa3d),a
    ld a,(context_slot)
    jp $a97b
context_kind:
    db 0
context_slot:
    db 0
context_choice:
    db 0
context_range:
    defs 8
