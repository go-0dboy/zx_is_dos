; Two supported create types and original iS-DOS action labels.
; Modal is drawn by the same ProfROM frame/glyph routines as the root list.
org $ce40
show_context:
    xor a
    ld (context_choice),a
draw_context:
    ld hl,context_descriptor
    ld de,$e800
    ld bc,16
    ldir
    ld a,(context_kind)
    or a
    jr z,frame
    ld a,10
    ld ($e802),a
frame:
    ld hl,0
    call $c900
    ; Erase both interior rows, including old list pixels.
    ld a,(context_choice)
    or a
    ld a,$32
    jr nz,clear_first
    ld a,$29
clear_first:
    ld ($e806),a
    call $cbb5
    ld a,1
    ld ($e800),a
    ld a,(context_choice)
    or a
    ld a,$32
    jr z,clear_second
    ld a,$29
clear_second:
    ld ($e806),a
    call $cbb5
    ld a,(context_kind)
    or a
    ld hl,create_trd
    jr z,first_text
    ld hl,delete_text
first_text:
    push hl
    ld a,(context_kind)
    add a,9
    ld h,a
    ld l,9
    ld a,(context_choice)
    or a
    ld a,$32
    jr nz,first_attr
    ld a,$29
first_attr:
    call pos
    ld a,1
    ld ($e801),a
    pop hl
    call puts
    ld a,(context_kind)
    or a
    ld hl,create_isdos
    jr z,second_text
    ld hl,active_text
second_text:
    push hl
    ld a,(context_kind)
    add a,10
    ld h,a
    ld l,9
    ld a,(context_choice)
    or a
    ld a,$32
    jr z,second_attr
    ld a,$29
second_attr:
    call pos
    ld a,1
    ld ($e801),a
    pop hl
    call puts
context_release:
    ld bc,$00fe
    in a,(c)
    and $1f
    cp $1f
    jr nz,context_release
context_poll:
    ld bc,$fefe
    in a,(c)
    bit 0,a
    jr nz,context_enter
    ld bc,$7ffe
    in a,(c)
    bit 0,a
    jp z,draw_entry
    ld bc,$effe
    in a,(c)
    and $18
    cp $18
    jr z,context_poll
    ld a,(context_choice)
    xor 1
    ld (context_choice),a
    jp draw_context
context_enter:
    ld bc,$fbfe
    in a,(c)
    bit 0,a
    jp z,draw_entry
    ld bc,$bffe
    in a,(c)
    bit 0,a
    jr nz,context_poll
    ld a,(context_kind)
    or a
    jp z,choose_gap
    jp choose_record
context_descriptor:
    db 0,0,9,9,2,14,$32,15,$80,$32,6,19,32,0,17,12
create_trd:
    db 67,114,101,97,116,101,32,60,84,82,45,68,79,83,62,0
create_isdos:
    db 67,114,101,97,116,101,32,60,73,115,68,79,83,62,0
delete_text:
    db 68,101,108,101,116,101,0
active_text:
    db 65,99,116,105,118,101,47,73,110,97,99,116,105,118,101,0
