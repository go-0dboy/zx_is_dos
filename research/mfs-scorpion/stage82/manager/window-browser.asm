; Lab82: real hierarchical browser, full scrolling list and original frame renderer.
; #8000..#827f scratch row map is rebuilt before display, never used by writes.
org $9a20
cold:
    xor a
    ld (level),a
    jp $8c20
entry:
    xor a
    ld (selection),a
    ld (scroll),a
    call build_map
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
    ld hl,descriptor
    ld de,$e800
    ld bc,16
    ldir
    ld hl,$d510
    ld de,$e820
    ld bc,64
    ldir
    db $dd,$21,$00,$e8
    db $fd,$21,$20,$e8
    ; Header follows original placement; identify Pentagon port, not Scorpion build.
    ld hl,$0006
    ld a,$2a
    call pos
    ld hl,heading
    call puts
    ld hl,$0106
    ld a,$2b
    call pos
    ld hl,monitor
    call puts
    ld hl,$0206
    ld a,$29
    call pos
    ld hl,port_label
    call puts
    ld hl,$0309
    ld a,$2b
    call pos
    ld hl,utility
    call puts
    ld a,(level)
    or a
    jp z,top_screen
    ld hl,descriptor
    ld de,$e800
    ld bc,16
    ldir
    ; Root/global window geometry of reference: x16..239, y32..167.
    ld hl,$58a3
    ld b,15
    ld c,26
    ld a,($8fe8)
    or a
    jr z,fill_row
    ld a,6
    ld ($e802),a
    ld a,4
    ld ($e803),a
    ld a,24
    ld ($e805),a
    ld c,a
    ld a,(row_count)
    cp 14
    jr c,child_height
    ld a,14
child_height:
    ld ($e804),a
    ld b,a
    ld hl,$58c4
fill_row:
    push bc
    push hl
    ld b,c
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
    ld hl,$0409
    ld a,($8fe8)
    or a
    jr z,title_pos
    ld hl,$050c
title_pos:
    ld a,$31
    call pos
    ld hl,part_title
    ld a,($8fe8)
    or a
    jr z,title_ready
    ld hl,disk_title
title_ready:
    call puts
    ld a,(scroll)
    ld (row_index),a
    ld a,6
    ld (line_y),a
row_loop:
    ld a,(row_index)
    ld b,a
    ld a,(row_count)
    cp b
    jp z,footer
    ld a,(line_y)
    ld h,a
    ld l,4
    ld a,(selection)
    cp b
    ld a,$39
    jr nz,row_attr
    push hl
    ld a,h
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld de,$5804
    add hl,de
    ld b,24
highlight_loop:
    ld (hl),$29
    inc hl
    djnz highlight_loop
    pop hl
    ld a,$29
row_attr:
    ld (row_color),a
    call pos
    ld a,(row_index)
    call map_ptr
    ld a,(hl)
    inc hl
    cp $ff
    jp z,draw_back
    cp $fd
    jp z,draw_mfs
    cp $fe
    jp z,draw_gap
    call record_ptr
    ld (row_ptr),hl
    ld a,(hl)
    ld (kind),a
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
    ld a,(line_y)
    ld h,a
    ld l,11
    ld a,(row_color)
    call pos
    ld a,(kind)
    and $7f
    ld hl,other_type
    cp 1
    jr nz,try_micro
    ld hl,trd_type
    jr type_ready
try_micro:
    cp 2
    jr nz,try_isdos
    ld hl,micro_type
    jr type_ready
try_isdos:
    cp 3
    jr nz,try_bad
    ld hl,isdos_type
    jr type_ready
try_bad:
    cp 4
    jr nz,type_ready
    ld hl,bad_type
type_ready:
    call puts
    ld hl,(row_ptr)
    ld de,6
    add hl,de
    jr draw_length
draw_back:
    ld a,($8fe8)
    or a
    jr nz,child_back
    ld a,(line_y)
    ld h,a
    ld l,3
    ld a,(row_color)
    call pos
    ld hl,back_text
    call puts
    ; Keep selection band x32..223; padding at x24 belongs to the gray margin.
    ld a,(line_y)
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld de,$5803
    add hl,de
    ld (hl),$39
    jr next_row
child_back:
    ld hl,back_text
    call puts
    jr next_row
draw_mfs:
    ld hl,mfs_text
    call puts
    ld hl,$8c1c
    jr draw_length
draw_gap:
    push hl
    ld hl,unused
    call puts
    pop hl
draw_length:
    push hl
    ld a,(line_y)
    ld h,a
    ld l,21
    ld a,(level)
    cp 1
    jr nz,size_col
    ld l,15
size_col:
    ld a,(row_color)
    call pos
    pop hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    inc hl
    ld c,(hl)
    inc hl
    ld b,(hl)
    call size_text
next_row:
    ld a,(row_index)
    inc a
    ld (row_index),a
    ld a,(line_y)
    inc a
    ld (line_y),a
    cp 20
    jp c,row_loop
footer:
    ld hl,$1504
    ld a,$29
    call pos
    ld a,(level)
    cp 1
    ld hl,nav_global
    jr z,nav_ready
    ld hl,nav1
    ld a,($8fe8)
    or a
    jr z,nav_ready
    ld hl,nav_child
nav_ready:
    call puts
    jp $8dea
top_screen:
    ld hl,$0607
    ld a,(selection)
    or a
    ld a,$29
    jr nz,top_prev
    ld a,$30
top_prev:
    call pos
    ld hl,previous
    call puts
    ld hl,$0c07
    ld a,$29
    call pos
    ld hl,hdd_label
    call puts
    ld hl,$0e07
    ld a,(selection)
    or a
    ld a,$29
    jr z,top_part
    ld a,$30
top_part:
    call pos
    ld hl,part_manager
    call puts
    jp $8dea
size_text:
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
    jp puts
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

; Enter and movement use logical row map; legacy disk operations use real slot.
keys:
    ld a,(level)
    or a
    jp z,top_keys
    ld bc,$fefe
    in a,(c)
    bit 0,a
    jr nz,enter_key
    ld bc,$effe
    in a,(c)
    bit 4,a
    jp z,down
    bit 3,a
    jp z,up
    ld bc,$7ffe
    in a,(c)
    bit 0,a
    jp z,back_level
    jp fallback
enter_key:
    ld bc,$bffe
    in a,(c)
    bit 0,a
    jp nz,fallback
    ld a,(selection)
    call map_ptr
    ld a,(hl)
    cp $ff
    jp z,back_level
    cp $fd
    jr z,enter_mfs
    cp $fe
    jp z,$a806 ; existing explicit create/edit workflow, never implicit write
    call real_page
    jp $8e8f
enter_mfs:
    ld a,2
    ld (level),a
    jp entry
back_level:
    ld a,($8fe8)
    or a
    jp nz,$8c66
    ld a,(level)
    dec a
    ld (level),a
    jp entry
down:
    ld a,(selection)
    inc a
    ld b,a
    ld a,(row_count)
    cp b
    jp z,$8df6
    ld a,b
    ld (selection),a
    ld b,a
    ld a,(scroll)
    add a,14
    cp b
    jr nz,redraw
    ld a,(scroll)
    inc a
    ld (scroll),a
    jr redraw
up:
    ld a,(selection)
    or a
    jp z,$8df6
    dec a
    ld (selection),a
    ld b,a
    ld a,(scroll)
    cp b
    jr c,redraw
    jr z,redraw
    ld a,b
    ld (scroll),a
redraw:
    jp draw_entry
real_page:
    ld e,a
    and 3
    ld e,a
    ld a,(hl)
    srl a
    srl a
    ld ($8fe9),a
    ret
fallback:
    ld bc,$7ffe
    in a,(c)
    bit 3,a
    jp z,down
    ld bc,$dffe
    in a,(c)
    bit 0,a
    jp z,up
    ld a,(level)
    cp 1
    jr z,global_keys
    ; Preserve all existing C/M/R and numeric actions. Page is selected slot/4.
    ld a,(selection)
    call map_ptr
    ld a,(hl)
    cp 63
    jr nc,old_poll
    call real_page
old_poll:
    ld a,($8fe8)
    jp $8e04
global_keys:
    ld bc,$fbfe
    in a,(c)
    bit 0,a
    jp z,$8f09
    jp $8df6
top_keys:
    ld bc,$fefe
    in a,(c)
    bit 0,a
    jr nz,top_normal
    ld bc,$effe
    in a,(c)
    and $18
    cp $18
    jr z,top_normal
    ld a,(selection)
    xor 1
    ld (selection),a
    jp draw_entry
top_normal:
    ld bc,$dffe
    in a,(c)
    bit 0,a
    jr z,open_global
    ld bc,$bffe
    in a,(c)
    bit 0,a
    jr nz,top_zero
    ld a,(selection)
    or a
    jp z,$8f09
    jr open_global
top_zero:
    ld bc,$effe
    in a,(c)
    bit 0,a
    jp z,$8f09
    ld bc,$fbfe
    in a,(c)
    bit 0,a
    jp z,$8f09
    jp $8df6
open_global:
    ld a,1
    ld (level),a
    jp entry
map_ptr:
    ld l,a
    ld h,0
    ld e,l
    ld d,h
    add hl,hl
    add hl,hl
    add hl,de
    ld de,$8000
    add hl,de
    ret
record_ptr:
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld de,$8800
    add hl,de
    ret
descriptor:
    db 0,0,5,3,15,26,$39,3,0,$32,6,40,0,0,0,0
level:
    db 0
selection:
    db 0
scroll:
    db 0
row_count:
    db 0
line_y:
    db 0
row_index:
    db 0
row_color:
    db 0
kind:
    db 0
row_ptr:
    dw 0
heading:
    db 80,114,111,102,101,115,115,105,111,110,97,108,32,69,120,116,101,110,116,105,111,110,0
monitor:
    db 83,104,97,100,111,119,32,83,101,114,118,105,99,101,32,109,111,110,105,116,111,114,0
port_label:
    db 80,101,110,116,97,103,111,110,32,112,111,114,116,0
utility:
    db 72,97,114,100,32,100,105,115,107,32,117,116,105,108,105,116,121,0
part_title:
    db 83,101,108,101,99,116,32,80,97,114,116,105,116,105,111,110,0
disk_title:
    db 83,101,108,101,99,116,32,100,105,115,107,0
back_text:
    db 32,32,46,46,0
mfs_text:
    db 32,77,70,83,0
unused:
    db 32,85,110,117,115,101,100,0
trd_type:
    db 60,84,82,45,68,79,83,62,0
micro_type:
    db 60,77,105,99,114,111,68,79,83,62,0
isdos_type:
    db 60,73,115,68,79,83,62,0
bad_type:
    db 60,66,65,68,62,0
other_type:
    db 60,79,116,104,101,114,62,0
kb:
    db 32,75,98,0
mb:
    db 32,77,98,0
gb:
    db 32,71,98,0
nav1:
    db 77,32,77,101,110,117,32,32,32,67,32,69,100,105,116,32,32,32,81,32,69,120,105,116,0
nav_child:
    db 69,110,116,101,114,32,67,111,112,121,32,32,32,82,32,66,97,99,107,0
nav_global:
    db 69,110,116,101,114,32,83,101,108,101,99,116,32,32,32,81,32,69,120,105,116,0
previous:
    db 48,46,32,80,114,101,118,105,111,117,115,32,109,101,110,117,0
hdd_label:
    db 72,68,68,58,32,77,97,115,116,101,114,0
part_manager:
    db 80,46,32,80,97,114,116,105,116,105,111,110,32,109,97,110,97,103,101,114,0
