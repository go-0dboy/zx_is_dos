; Lab10 RAM browser: independent screen and keyboard, all disk access read-only.
render:
    call clear
    ld hl,title
    call puts
    ld a,(level)
    or a
    ld hl,local_title
    jr z,render_title
    ld hl,disk_title
render_title:
    call puts
    ld a,(page)
    call hex8
    ld hl,columns
    call puts
    ld a,(page)
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld de,(table_ptr)
    add hl,de
    ld (row_ptr),hl
    ld a,1
    ld (row_index),a
render_row:
    ld a,(page)
    cp 7
    jr nz,row_slot
    ld a,(row_index)
    cp 8
    jp z,render_help
row_slot:
    ld hl,(row_ptr)
    ld a,(hl)
    or a
    jp z,row_advance
    ld a,(row_index)
    call putchar
    ld a,32
    call glyph
    ld hl,(row_ptr)
    ld a,(hl)
    call hex8
    ld a,32
    call glyph
    ld hl,(row_ptr)
    ld de,10
    add hl,de
    ld b,6
render_name:
    ld a,(hl)
    cp 32
    jr c,render_space
    cp 127
    jr c,render_name_char
render_space:
    ld a,32
render_name_char:
    call glyph
    inc hl
    djnz render_name
    ld a,32
    call glyph
    ld hl,(row_ptr)
    inc hl
    call hex32
    ld a,32
    call glyph
    ld hl,(row_ptr)
    ld de,6
    add hl,de
    call hex32
    call newline
row_advance:
    ld hl,(row_ptr)
    ld de,16
    add hl,de
    ld (row_ptr),hl
    ld a,(row_index)
    inc a
    ld (row_index),a
    cp 9
    jr nz,render_row
render_help:
    ld hl,help
    call puts
    ld a,$a5
    ld ($9000),a
    ld a,($9001)
    inc a
    ld ($9001),a
keywait:
    ; wait for complete release before accepting another key
    ld bc,$00fe
    in a,(c)
    and 31
    cp 31
    jr nz,keywait
key_poll:
    ld bc,$fbfe
    in a,(c)
    bit 0,a
    jp z,exit_browser
    bit 3,a
    jp z,root_reload
    ld bc,$7ffe
    in a,(c)
    bit 3,a
    jr z,next_page
    ld bc,$dffe
    in a,(c)
    bit 0,a
    jr z,prev_page
    ld bc,$effe
    in a,(c)
    bit 0,a
    jp z,root_reload
    bit 2,a
    ld e,7
    jp z,select_row
    bit 3,a
    ld e,6
    jp z,select_row
    bit 4,a
    ld e,5
    jp z,select_row
    ld bc,$f7fe
    in a,(c)
    ld e,0
    bit 0,a
    jp z,select_row
    inc e
    bit 1,a
    jp z,select_row
    inc e
    bit 2,a
    jp z,select_row
    inc e
    bit 3,a
    jp z,select_row
    inc e
    bit 4,a
    jp z,select_row
    jr key_poll
next_page:
    ld a,(page)
    inc a
    and 7
    ld (page),a
    jp render
prev_page:
    ld a,(page)
    add a,7
    and 7
    ld (page),a
    jp render
select_row:
    ld a,(level)
    or a
    jp nz,keywait
    ld a,(page)
    add a,a
    add a,a
    add a,a
    add a,e
    cp 63
    jp nc,keywait
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld de,$a600
    add hl,de
    ld a,(hl)
    cp 1
    jp nz,keywait
    inc hl
    call load_descriptor_span
    call verify_span
    jp c,error_bounds
    call index_limits
    jp c,error_bounds
    ld bc,$aa00
    call read_pair
    jp c,error_ata
    ld hl,($adfc)
    ld de,$5254
    or a
    sbc hl,de
    jp nz,error_disk
    ld hl,($adfe)
    ld de,$aa54
    or a
    sbc hl,de
    jp nz,error_disk
    ld hl,$aa00
    ld (table_ptr),hl
    ld a,1
    ld (level),a
    xor a
    ld (page),a
    jp render
exit_browser:
    ld a,$5a
    ld ($9000),a
    halt
    jp exit_browser
clear:
    ld hl,$4000
    ld de,$4001
    ld bc,6143
    ld (hl),0
    ldir
    ld hl,$5800
    ld de,$5801
    ld bc,767
    ld (hl),56
    ldir
    xor a
    ld (cursor_x),a
    ld (cursor_y),a
    ret
puts:
    ld a,(hl)
    inc hl
    or a
    ret z
    cp 13
    jr z,puts_newline
    call glyph
    jr puts
puts_newline:
    call newline
    jr puts
newline:
    xor a
    ld (cursor_x),a
    ld a,(cursor_y)
    inc a
    ld (cursor_y),a
    ret
putchar:
    add a,48
    jp glyph
hex32:
    push hl
    inc hl
    inc hl
    inc hl
    ld b,4
hex32_loop:
    ld a,(hl)
    call hex8
    dec hl
    djnz hex32_loop
    pop hl
    ret
hex8:
    push af
    rrca
    rrca
    rrca
    rrca
    and 15
    call nibble
    pop af
    and 15
nibble:
    add a,48
    cp 58
    jr c,glyph
    add a,7
; ROM48 character set, mapped by OUT #7FFD on entry. Preserves caller registers.
glyph:
    push af
    push bc
    push de
    push hl
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    ld de,$3c00
    add hl,de
    push hl
    ld a,(cursor_y)
    and 7
    rrca
    rrca
    rrca
    ld e,a
    ld a,(cursor_x)
    or e
    ld e,a
    ld a,(cursor_y)
    and 24
    add a,64
    ld d,a
    pop hl
    ld b,8
char_pixels:
    ld a,(hl)
    ld (de),a
    inc hl
    inc d
    djnz char_pixels
    ld a,(cursor_x)
    inc a
    and 31
    ld (cursor_x),a
    pop hl
    pop de
    pop bc
    pop af
    ret
cursor_x:
    db 0
cursor_y:
    db 0
level:
    db 0
page:
    db 0
table_ptr:
    dw 0
row_ptr:
    dw 0
row_index:
    db 0
title:
    db 72,68,68,32,77,65,78,65,71,69,82,32,47,32,76,65,66,49,48,32,32,82,69,65,68,32,79,78,76,89,13,13,0
local_title:
    db 77,70,83,32,76,79,67,65,76,32,80,65,82,84,73,84,73,79,78,83,32,32,80,65,71,69,32,0
disk_title:
    db 84,82,68,32,67,79,76,76,69,67,84,73,79,78,32,32,32,32,32,32,32,32,80,65,71,69,32,0
columns:
    db 13,13,35,32,84,89,32,78,65,77,69,32,32,32,83,84,65,82,84,32,32,32,32,83,69,67,84,79,82,83,13,0
help:
    db 13,84,89,32,48,49,32,84,82,68,32,48,51,32,73,83,68,79,83,32,48,52,32,66,65,68,13,56,51,32,65,67,84,73,86,69,32,73,83,68,79,83,13,72,69,88,58,32,65,66,83,79,76,85,84,69,32,76,66,65,32,47,32,53,49,50,66,32,67,79,85,78,84,13,13,49,45,56,32,79,80,69,78,32,67,79,76,76,69,67,84,73,79,78,13,78,47,80,32,80,65,71,69,32,32,82,47,48,32,66,65,67,75,32,32,81,32,69,88,73,84,0
msg_error:
    db 77,70,83,32,82,69,65,68,32,69,82,82,79,82,58,32,0
