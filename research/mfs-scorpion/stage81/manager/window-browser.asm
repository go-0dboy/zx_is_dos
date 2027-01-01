; Lab81: windowed browser using relocated ProfROM glyph and frame routines.
; No media I/O. The existing #8800 table and #8fe9 page remain authoritative.
org $9a20
entry:
    xor a
    ld (selection),a
draw_entry:
    ld hl,$4000
    ld de,$4001
    ld bc,$17ff
    ld (hl),0
    ldir
    ld hl,$5800
    ld de,$5801
    ld bc,$02ff
    ld (hl),$29
    ldir
    ; Original descriptor ABI, frame style 0; 6 pixel glyphs.
    ld hl,descriptor
    ld de,$e800
    ld bc,16
    ldir
    ld hl,$d510
    ld de,$e820
    ld bc,64
    ldir
    db $dd,$21,$00,$e8 ; ld ix,#e800
    db $fd,$21,$20,$e8 ; ld iy,#e820
    ; Background interior: 16 rows x 26 attribute cells.
    ld hl,$58a3
    ld b,16
fill_row:
    push bc
    push hl
    ld b,26
fill_cell:
    ld (hl),$39
    inc hl
    djnz fill_cell
    pop hl
    ld de,32
    add hl,de
    pop bc
    djnz fill_row
    ld hl,0
    call $c900
    ; Title and header use the same renderer as the list.
    ld hl,$0101
    ld a,$29
    call pos
    ld hl,heading
    call puts
    ld hl,$040a
    ld a,$32
    call pos
    ld hl,part_title
    ld a,($8fe8)
    or a
    jr z,title_ready
    ld hl,disk_title
title_ready:
    call puts
    ld hl,$0504
    ld a,$39
    call pos
    ld hl,page_label
    call puts
    ld a,($8fe9)
    inc a
    ld l,a
    ld h,0
    call decimal
    ld a,($920b)
    or a
    jr z,rows
    ld hl,$0704
    ld a,$39
    call pos
    ld hl,unused
    call puts
    jp footer
rows:
    ld a,($8fe9)
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld de,$8800
    add hl,de
    ld (row_ptr),hl
    xor a
    ld (row_index),a
row_loop:
    ld a,($8fe9)
    cp 15
    jr nz,row_valid
    ld a,(row_index)
    cp 3
    jp z,footer
row_valid:
    ld hl,(row_ptr)
    ld a,(hl)
    or a
    jp z,next_row
    ld (kind),a
    ld a,(row_index)
    add a,7
    ld h,a
    ld l,4
    ld a,(row_index)
    ld b,a
    ld a,(selection)
    cp b
    ld a,$39
    jr nz,row_attr
    ; Original selection spans the entire interior.
    push hl
    ld a,h
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld de,$5803
    add hl,de
    ld b,26
highlight_loop:
    ld (hl),$29
    inc hl
    djnz highlight_loop
    pop hl
    ld a,$29
row_attr:
    call pos
    ld a,(kind)
    bit 7,a
    ld a,32
    jr z,no_star
    ld a,42
no_star:
    call $c850
    ld hl,(row_ptr)
    ld de,10
    add hl,de
    ld b,6
name_loop:
    ld a,(hl)
    cp 32
    jr c,name_blank
    cp 127
    jr c,name_print
name_blank:
    ld a,32
name_print:
    call $c850
    inc hl
    djnz name_loop
    ld a,32
    call $c850
    ld a,(kind)
    and $7f
    ld hl,other_type
    cp 1
    jr nz,try_isdos
    ld hl,trd_type
    jr type_ready
try_isdos:
    cp 3
    jr nz,type_ready
    ld hl,isdos_type
type_ready:
    call puts
    ld a,32
    call $c850
    ld a,32
    call $c850
    ld hl,(row_ptr)
    ld de,6
    add hl,de
    ld e,(hl)
    inc hl
    ld d,(hl)
    inc hl
    ld c,(hl)
    inc hl
    ld b,(hl)
    ; BC:DE sectors. Select KiB, MiB or GiB so 16-bit decimal fits.
    ld a,b
    or c
    jr nz,megabytes
    ld a,d
    cp 8
    jr nc,megabytes
    srl d
    rr e
    ex de,hl
    call decimal
    ld hl,kb
    jr units
megabytes:
    ld h,b
    ld l,c
    ld a,h
    cp 8
    ld a,11
    jr c,shift_size
    ld a,21
shift_size:
    push af
shift_loop:
    srl h
    rr l
    rr d
    rr e
    dec a
    jr nz,shift_loop
    ex de,hl
    call decimal
    pop af
    cp 11
    ld hl,mb
    jr z,units
    ld hl,gb
units:
    call puts
next_row:
    ld hl,(row_ptr)
    ld de,16
    add hl,de
    ld (row_ptr),hl
    ld a,(row_index)
    inc a
    ld (row_index),a
    cp 4
    jp c,row_loop
footer:
    ld hl,$1601
    ld a,$29
    call pos
    ld hl,nav1
    ld a,($8fe8)
    or a
    jr z,nav_ready
    ld hl,nav_child
nav_ready:
    call puts
    ld hl,$1701
    ld a,$29
    call pos
    ld hl,nav2
    call puts
    jp $8dea
; H=row, L=byte column. Reset renderer relative position.
pos:
    ld ($e806),a
    ld a,h
    ld ($e802),a
    ld a,l
    ld ($e803),a
    xor a
    ld ($e800),a
    ld ($e801),a
    ret
puts:
    ld a,(hl)
    inc hl
    or a
    ret z
    call $c850
    jr puts
; Print unsigned HL, leading zero suppression.
decimal:
    ld bc,10000
    ld e,0
    call digit
    ld bc,1000
    call digit
    ld bc,100
    call digit
    ld bc,10
    call digit
    ld a,l
    add a,48
    jp $c850
digit:
    ld d,48
digit_loop:
    or a
    sbc hl,bc
    jr c,digit_done
    inc d
    jr digit_loop
digit_done:
    add hl,bc
    ld a,d
    cp 48
    jr nz,digit_emit
    ld a,e
    or a
    ret z
digit_emit:
    ld e,1
    ld a,d
    jp $c850

; Poll extra physical keys before existing dispatcher. Existing shortcuts
; remain intact, including direct 1-4 and all destructive confirmation paths.
keys:
    ld bc,$fefe
    in a,(c)
    bit 0,a
    jr nz,enter_key
    ld bc,$effe
    in a,(c)
    bit 4,a
    jr z,down
    bit 3,a
    jr z,up
    jr fallback
enter_key:
    ld bc,$bffe
    in a,(c)
    bit 0,a
    jr nz,fallback
    ld a,(selection)
    ld e,a
    jp $8e8f
down:
    ld a,(selection)
    inc a
    and 3
    jr moved
up:
    ld a,(selection)
    add a,3
    and 3
moved:
    ld (selection),a
    ; Avoid selecting nonexistent descriptors (including slot 63).
    ld a,($8fe9)
    add a,a
    add a,a
    ld b,a
    ld a,(selection)
    add a,b
    cp 63
    jr nc,reset_selection
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld de,$8800
    add hl,de
    ld a,(hl)
    or a
    jr nz,redraw
reset_selection:
    xor a
    ld (selection),a
redraw:
    jp draw_entry
fallback:
    ld a,($8fe8)
    jp $8e04
descriptor:
    db 0,0,5,3,16,26,$39,3,0,$32,6,40,0,0,0,0
selection:
    db 0
row_index:
    db 0
kind:
    db 0
row_ptr:
    dw 0
heading:
    db 72,97,114,100,32,100,105,115,107,32,117,116,105,108,105,116,121,0
part_title:
    db 83,101,108,101,99,116,32,80,97,114,116,105,116,105,111,110,0
disk_title:
    db 83,101,108,101,99,116,32,100,105,115,107,0
page_label:
    db 80,97,103,101,32,0
unused:
    db 85,110,117,115,101,100,0
trd_type:
    db 60,84,82,45,68,79,83,62,0
isdos_type:
    db 60,73,115,68,79,83,62,32,0
other_type:
    db 60,79,116,104,101,114,62,32,0
kb:
    db 32,75,98,0
mb:
    db 32,77,98,0
gb:
    db 32,71,98,0
nav1:
    db 69,110,116,101,114,32,79,112,101,110,32,77,32,77,101,110,117,32,67,32,69,100,105,116,0
nav2:
    db 54,47,55,32,77,111,118,101,32,80,47,78,32,80,97,103,101,32,81,32,69,120,105,116,0
nav_child:
    db 69,110,116,101,114,32,67,111,112,121,32,82,32,66,97,99,107,0
