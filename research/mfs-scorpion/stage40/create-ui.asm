; UI in fixed RAM2. Creator runs in bitmap RAM and returns explicitly.
create_prompt:
    call clear
    ld hl,create_title
    call puts
create_type:
    call create_key
    cp 120
    jp z,$8c20
    cp 116
    jr z,create_trd
    cp 105
    jr nz,create_type
    ld a,3
    ld (ui_type),a
    ld hl,size_title
    jr create_size
create_trd:
    ld a,1
    ld (ui_type),a
    ld hl,count_title
create_size:
    call puts
create_digit:
    call create_key
    cp 49
    jr c,create_digit
    cp 58
    jr nc,create_digit
    call glyph
    sub 48
    ld (ui_count),a
    ld (ui_size+1),a
    ld hl,name_title
    call puts
    ld hl,ui_name
    ld b,6
name_clear:
    ld (hl),32
    inc hl
    djnz name_clear
    ld hl,ui_name
    ld d,6
name_keys:
    push hl
    push de
    call create_key
    pop de
    pop hl
    cp 13
    jr z,name_end
    cp 48
    jr c,name_keys
    cp 58
    jr c,name_accept
    cp 97
    jr c,name_keys
    cp 123
    jr nc,name_keys
name_accept:
    ld (hl),a
    inc hl
    call glyph
    dec d
    jr nz,name_keys
name_end:
    ld a,(ui_name)
    cp 32
    jp z,$8c20
    xor a
    ld (ui_confirm),a
create_invoke:
    ld hl,$a000
    ld de,$4000
    ld bc,creator_len
    ldir
    ld a,(ui_type)
    ld ($4702),a
    ld a,(ui_count)
    ld ($4703),a
    ld a,(ui_confirm)
    ld ($4704),a
    ld hl,(ui_size)
    ld ($4706),hl
    ld hl,ui_name
    ld de,$4710
    ld bc,6
    ldir
    jp $4000
create_return:
    ld sp,$b000
    ld a,($4700)
    ld (ui_result),a
    ld hl,($4708)
    ld (ui_start),hl
    ld hl,($470a)
    ld (ui_start+2),hl
    ld hl,($470c)
    ld (ui_end),hl
    ld hl,($470e)
    ld (ui_end+2),hl
    call clear
    ld a,(ui_result)
    cp $a5
    jp z,$8c20
    cp $a6
    jr nz,create_error
    ld hl,range_title
    call puts
    ld hl,ui_start
    call hex32
    ld hl,until_title
    call puts
    ld hl,ui_end
    call hex32
    ld hl,confirm_title
    call puts
create_confirm:
    call create_key
    cp 113
    jp z,$8c20
    cp 121
    jr nz,create_confirm
    ld a,$59
    ld (ui_confirm),a
    jp create_invoke
create_error:
    ld hl,create_error_title
    call puts
    ld a,(ui_result)
    call hex8
create_error_wait:
    call create_key
    jp $8c20
; Direct matrix keyboard, accepts a single key after full release.
create_key:
    ld bc,$00fe
    in a,(c)
    and 31
    cp 31
    jr nz,create_key
create_scan:
    ld bc,$fefe
    ld hl,keyboard
    ld d,8
create_row:
    in a,(c)
    ld e,5
create_bit:
    bit 0,a
    jr z,create_found
    srl a
    inc hl
    dec e
    jr nz,create_bit
    scf
    rl b
    dec d
    jr nz,create_row
    jr create_scan
create_found:
    ld a,(hl)
    or a
    jr z,create_key
    ret
keyboard:
    db 0,122,120,99,118,97,115,100,102,103,113,119,101,114,116,49,50,51,52,53,48,57,56,55,54,112,111,105,117,121,13,108,107,106,104,32,0,109,110,98
ui_type:
    db 0
ui_count:
    db 0
ui_confirm:
    db 0
ui_size:
    dw 0
ui_name:
    defs 6
ui_result:
    db 0
ui_start:
    dw 0
    dw 0
ui_end:
    dw 0
    dw 0
