; RAM6 resident, #EA10..#EFFF. #F000..#F3FF UI-only root snapshot.
; The existing creator remains the sole writer and independently validates.
org $ea10
    jp begin_create
    jp begin_action
    jp after_draw
    jp creator_return
begin_create:
    ; Cache chosen type; calculate prospective limits using cached IDENTIFY.
    ld a,(context_choice)
    or a
    ld a,1
    jr z,type_ready
    ld a,3
type_ready:
    ld ($aa32),a
    xor a
    ld ($aa3d),a
    ld ($aa34),a
    ld (dialog_state),a
    ld hl,$aa37
    ld de,$aa38
    ld bc,5
    ld (hl),32
    ldir
    xor a
    ld (name_count),a
    ld a,5
    ld (dialog_state),a
    jp draw_entry
name_start:
    xor a
    ld (dialog_state),a
name_draw:
    ld hl,name_descriptor
    call box
    ld hl,$0a0b
    call red_pos
    ld hl,name_title
    call puts
    ld hl,$0b0b
    call red_pos
    ld hl,$aa37
    ld b,6
name_print:
    ld a,(hl)
    call $c850
    inc hl
    djnz name_print
    ld a,(name_count)
    cp 6
    jr z,name_input
    ld ($e801),a
    ld a,95
    call $c850
name_input:
    call edit_key
    cp 27
    jp z,cancel_input
    cp 13
    jr z,name_accept
    cp 8
    jr z,name_back
    cp 48
    jr c,name_input
    cp 58
    jr c,name_add
    cp 97
    jr c,name_input
    cp 123
    jr nc,name_input
name_add:
    ld e,a
    ld a,(name_count)
    cp 6
    jr z,name_input
    call name_ptr
    ld (hl),e
    ld hl,name_count
    inc (hl)
    jr name_draw
name_back:
    ld a,(name_count)
    or a
    jr z,name_input
    dec a
    ld (name_count),a
    call name_ptr
    ld (hl),32
    jr name_draw
name_accept:
    ld a,(name_count)
    or a
    jr z,name_input
    ; Restore browser then draw new window, not stacked old dialog.
    ld a,4
    ld (dialog_state),a
    jp draw_entry
name_ptr:
    ld l,a
    ld h,0
    ld bc,$aa37
    add hl,bc
    ret
size_begin:
    xor a
    ld (dialog_state),a
    ld hl,(context_range)
    ld de,(context_range+2)
    ; Mode3 creator requires the real gap to start at or above 1024.
    ld a,d
    or e
    jr nz,check_type
    ld a,h
    cp 4
    jp c,no_space
check_type:
    ld a,($aa32)
    cp 3
    jr nz,aligned
    call geometry_validate
    jp c,no_space
    ld hl,(context_range)
    ld de,(context_range+2)
    call geometry_align
    jp c,no_space
aligned:
    ex de,hl
    ld bc,(context_range+4)
    push hl
    ld h,b
    ld l,c
    or a
    sbc hl,de
    ex de,hl
    pop bc
    ld hl,(context_range+6)
    sbc hl,bc
    jp c,no_space
    ; HL:DE remaining sectors. iS-DOS is capped at 16382 KiB by creator.
    ld a,($aa32)
    cp 3
    jr nz,trd_max
    ld a,h
    or l
    ld hl,16382
    jr nz,isdos_cap
    ex de,hl
    srl h
    rr l
    ld bc,16382
    or a
    sbc hl,bc
    jr nc,isdos_capped
    add hl,bc
    jr isdos_cap
isdos_capped:
    ld hl,16382
isdos_cap:
    ld (max_size),hl
    ld de,256
    jr set_min
trd_max:
    ; Count complete 1281-sector virtual disks after 2 index sectors.
    ex de,hl
    ld bc,2
    or a
    sbc hl,bc
    jr nc,trd_count_init
    ld a,d
    or e
    jp z,no_space
    dec de
trd_count_init:
    xor a
    ld (trd_count),a
    ld bc,1281
trd_count_loop:
    or a
    sbc hl,bc
    jr nc,trd_count_more
    ld a,d
    or e
    jr z,trd_count_done
    dec de
trd_count_more:
    ld a,(trd_count)
    inc a
    ld (trd_count),a
    cp 63
    jr c,trd_count_loop
trd_count_done:
    ld a,(trd_count)
    ld l,a
    ld h,0
    ld (max_size),hl
    ld de,1
set_min:
    ld (min_size),de
    or a
    sbc hl,de
    jp c,no_space
    ld hl,(max_size)
    ld (input_value),hl
    ld a,1
    ld (replace_value),a
size_draw:
    ld hl,size_descriptor
    call box
    ld hl,$0909
    call red_pos
    ld a,($aa32)
    cp 3
    ld hl,size_title
    jr z,size_title_ready
    ld hl,disk_title_text
size_title_ready:
    call puts
    ld hl,$0a08
    call red_pos
    ld hl,min_text
    call puts
    ld hl,(min_size)
    call decimal
    ld hl,$0b08
    call red_pos
    ld hl,max_text
    call puts
    ld hl,(max_size)
    call decimal
    ld hl,$0c08
    call red_pos
    ld a,($aa32)
    cp 3
    ld hl,value_text
    jr z,value_ready
    ld hl,disk_value
value_ready:
    call puts
    ld hl,(input_value)
    call decimal
size_input:
    call edit_key
    cp 27
    jp z,cancel_input
    cp 13
    jr z,size_accept
    cp 8
    jr z,size_back
    sub 48
    cp 10
    jr nc,size_input
    ld e,a
    ld d,0
    ld a,(replace_value)
    or a
    jr z,append_digit
    xor a
    ld (replace_value),a
    ld hl,0
    jr digit_add
append_digit:
    ld hl,(input_value)
    ; Bound before multiply (max <= 16382). 1638*10+9 fits.
    ld bc,1638
    or a
    sbc hl,bc
    jr c,digit_mul
    jr nz,size_input
digit_mul:
    add hl,bc
    add hl,hl
    ld b,h
    ld c,l
    add hl,hl
    add hl,hl
    add hl,bc
digit_add:
    add hl,de
    ld bc,(max_size)
    or a
    sbc hl,bc
    jr c,digit_ok
    jr nz,size_input
digit_ok:
    add hl,bc
    ld (input_value),hl
    jp size_draw
size_back:
    xor a
    ld (replace_value),a
    ld hl,(input_value)
    ld bc,10
    ld de,0
div10:
    or a
    sbc hl,bc
    jr c,div_done
    inc de
    jr div10
div_done:
    ld (input_value),de
    jp size_draw
size_accept:
    ld hl,(input_value)
    ld bc,(min_size)
    or a
    sbc hl,bc
    jr c,size_input
    ld hl,(input_value)
    ld ($aa35),hl
    ld a,l
    ld ($aa33),a
    call begin_action
    ld a,3
    ld ($ae24),a
    call restore_range
    jp $a89c
cancel_input:
    xor a
    ld (dialog_state),a
    jp draw_entry
no_space:
    ld a,$ea
    ld ($aa4f),a
    ld a,3
    ld (dialog_state),a
    jp draw_entry
begin_action:
    ; Preserve root for UI only. Never used as a writer's input.
    ld hl,$8800
    ld de,$f000
    ld bc,1024
    ldir
    ld a,1
    ld (dialog_state),a
    ret
restore_range:
    ld hl,context_range
    ld de,$8204
    ld bc,8
    ldir
    ret
creator_return:
    ld a,(dialog_state)
    cp 1
    jr z,context_result
    call $8f29
    jp $a8f1
context_result:
    xor a
    ld (dialog_state),a
    ld a,($aa4f)
    cp $a5
    jp z,$8c20
    cp $a6
    ld a,3
    jr nz,return_draw
    ld a,2
return_draw:
    ld (dialog_state),a
    ld hl,$f000
    ld de,$8800
    ld bc,1024
    ldir
    call build_map
    jp draw_entry
after_draw:
    ld a,(dialog_state)
    cp 5
    jp z,name_start
    cp 4
    jp z,size_begin
    cp 2
    jr z,confirm_draw
    cp 3
    jr z,error_draw
    jp $f406
confirm_draw:
    ld hl,confirm_descriptor
    call box
    ld hl,$0a0b
    call red_pos
    ld hl,confirm_title
    call puts
    ld hl,$0b0e
    call red_pos
    ld hl,yn_text
    call puts
confirm_input:
    call edit_key
    cp 121
    jr z,confirm_yes
    cp 110
    jp z,context_cancel
    cp 27
    jp z,context_cancel
    cp 113
    jr nz,confirm_input
context_cancel:
    xor a
    ld (dialog_state),a
    jp $8c20
confirm_yes:
    ld a,1
    ld (dialog_state),a
    ld a,$59
    ld ($aa34),a
    ld a,($ae24)
    cp 3
    call z,restore_range
    jp $a89c
error_draw:
    ld hl,confirm_descriptor
    call box
    ld hl,$0a0b
    call red_pos
    ld hl,error_title
    call puts
    ld a,($aa4f)
    ld b,a
    srl a
    srl a
    srl a
    srl a
    call hex_digit
    ld a,b
    and 15
    call hex_digit
    ld hl,$0b0b
    call red_pos
    ld hl,error_exit
    call puts
error_input:
    call edit_key
    jp context_cancel
hex_digit:
    add a,48
    cp 58
    jr c,hex_print
    add a,7
hex_print:
    jp $c850
red_pos:
    ld a,$32
    jp pos
box:
    ld de,$e800
    ld bc,16
    ldir
    ld hl,0
    call $c900
box_row:
    call $cbb5
    ld a,($e800)
    inc a
    ld ($e800),a
    ld b,a
    ld a,($e804)
    cp b
    jr nz,box_row
    ret
; Physical Z80 key matrix. Shift+Space cancel, Shift+0 backspace.
edit_key:
    ld bc,$00fe
    in a,(c)
    and 31
    cp 31
    jr nz,edit_key
edit_poll:
    ld bc,$fefe
    in a,(c)
    bit 0,a
    jr nz,normal_key
    ld bc,$7ffe
    in a,(c)
    bit 0,a
    ld a,27
    ret z
    ld bc,$effe
    in a,(c)
    bit 0,a
    ld a,8
    ret z
    jr edit_poll
normal_key:
    ld bc,$fefe
    ld hl,$aa0a
    ld d,8
key_row:
    in a,(c)
    ld e,5
key_bit:
    bit 0,a
    jr z,key_found
    srl a
    inc hl
    dec e
    jr nz,key_bit
    scf
    rl b
    dec d
    jr nz,key_row
    jr edit_poll
key_found:
    ld a,(hl)
    or a
    jr z,edit_key
    ; The modifier may have arrived after polling row FEFE. Recheck once
    ; before accepting the decoded key, avoiding a literal 0 or SPACE.
    ld e,a
    ld bc,$fefe
    in a,(c)
    bit 0,a
    ld a,e
    ret nz
    cp 48
    ld a,8
    ret z
    ld a,e
    cp 32
    ld a,27
    ret z
    jp edit_key
name_descriptor:
    db 0,0,10,10,2,12,$32,15,$80,$32,6,16,32,0,17,12
size_descriptor:
    db 0,0,9,8,4,15,$32,15,$80,$32,6,20,32,0,17,12
confirm_descriptor:
    db 0,0,10,11,2,10,$32,15,$80,$32,6,14,32,0,17,12
name_title:
    db 69,110,116,101,114,32,110,97,109,101,58,0
size_title:
    db 69,110,116,101,114,32,115,105,122,101,40,75,98,41,0
disk_title_text:
    db 69,110,116,101,114,32,100,105,115,107,115,0
min_text:
    db 32,109,105,110,32,115,105,122,101,61,32,0
max_text:
    db 32,109,97,120,32,115,105,122,101,61,32,0
value_text:
    db 32,83,105,122,101,40,75,98,41,61,32,0
disk_value:
    db 32,68,105,115,107,115,61,32,0
confirm_title:
    db 65,114,101,32,121,111,117,32,115,117,114,101,63,0
yn_text:
    db 89,47,78,0
error_title:
    db 69,114,114,111,114,58,32,0
error_exit:
    db 80,114,101,115,115,32,107,101,121,0
dialog_state:
    db 0
name_count:
    db 0
max_size:
    dw 0
min_size:
    dw 0
input_value:
    dw 0
replace_value:
    db 0
trd_count:
    db 0
