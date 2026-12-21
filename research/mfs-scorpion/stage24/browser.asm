; Lab12: screen-only RAM; bitmap 4800-4BFF shared MFS table; 4C00-4C1F status, 4C20 code; SP 5800.
org $4c20
    di
    ld bc,$7ffd
    ld a,$10
    out (c),a
    ld sp,$5800
    xor a
    ld ($4c00),a
    ld a,1
    ld ($4c01),a
    ld de,0
    ld hl,0
    ld bc,$4800
    call ata_identify
    jp c,error_ata
    ld a,($4863)
    bit 1,a
    jp z,error_ata
    ld hl,($4878)
    ld de,($487a)
    ld (capacity),hl
    ld (capacity+2),de
    ld a,d
    or e
    or h
    or l
    jp z,error_ata
root_reload:
    ; MBR, first primary 53h partition only
    ld a,2
    ld ($4c01),a
    ld de,0
    ld hl,0
    ld bc,$4800
    call checked_read
    jp c,error_ata
    ld hl,($49fe)
    ld de,$aa55
    or a
    sbc hl,de
    jp nz,error_mbr
    ld hl,$49be
    ld b,4
mbr_scan:
    push hl
    ld de,4
    add hl,de
    ld a,(hl)
    pop hl
    cp $53
    jr z,mbr_found
    ld de,16
    add hl,de
    djnz mbr_scan
    jp error_mbr
mbr_found:
    ld de,$4c10
    ld bc,16
    ldir
    ; partition span: start >= 1, end <= device capacity
    ld hl,1
    ld (range_lo),hl
    ld hl,0
    ld (range_lo+2),hl
    ld hl,(capacity)
    ld (range_hi),hl
    ld hl,(capacity+2)
    ld (range_hi+2),hl
    ld hl,$4c18
    call load_span
    call verify_span
    jp c,error_bounds
    call index_limits
    jp c,error_bounds
    ld bc,$4800
    call read_pair
    jp c,error_ata
    ld hl,($4bfe)
    ld de,$aa54
    or a
    sbc hl,de
    jp nz,error_collection
    xor a
    ld (level),a
    ld (page),a
    ld hl,$4800
    ld (table_ptr),hl
    jp render
; Lab10 RAM browser: independent screen and keyboard, all disk access read-only.
render:
    call clear
    ld a,(level)
    or a
    ld hl,local_title
    jr z,render_title
    ld hl,disk_title
render_title:
    call puts
    ld a,(page)
    call hex8
    ld hl,scan_label
    call puts
    ld a,($5600)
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
    ld de,(table_ptr)
    add hl,de
    ld (row_ptr),hl
    ld a,1
    ld (row_index),a
render_row:
    ld a,(page)
    cp 15
    jr nz,row_slot
    ld a,(row_index)
    cp 4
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
    cp 5
    jr nz,render_row
render_help:
    ld hl,help
    call puts
    ld a,$a5
    ld ($4c00),a
    ld a,($4c01)
    inc a
    ld ($4c01),a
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
    jr key_poll
next_page:
    ld a,(page)
    inc a
    and 15
    ld (page),a
    jp render
prev_page:
    ld a,(page)
    add a,15
    and 15
    ld (page),a
    jp render
select_row:
    ld a,(level)
    or a
    jp nz,keywait
    ld a,(page)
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
    ld de,$4800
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
    ld bc,$4800
    call read_pair
    jp c,error_ata
    ld hl,($4bfc)
    ld de,$5254
    or a
    sbc hl,de
    jp nz,error_disk
    ld hl,($4bfe)
    ld de,$aa54
    or a
    sbc hl,de
    jp nz,error_disk
    ld hl,$4800
    ld (table_ptr),hl
    ld a,1
    ld (level),a
    xor a
    ld (page),a
    jp render
exit_browser:
    ld a,$5a
    ld ($4c00),a
    jp return_menu
return_menu:
    ; wait for Q release before restoring the ROM menu
    ld bc,$00fe
    in a,(c)
    and 31
    cp 31
    jr nz,return_menu
    ld sp,$5bff
    ld bc,$7ffd
    ld a,7
    out (c),a
    jp $281c
clear:
    ld hl,$4000
    ld de,$4001
    ld bc,2047
    ld (hl),0
    ldir
    ld hl,$5800
    ld de,$5801
    ld bc,255
    ld (hl),56
    ldir
    ld hl,$5900
    ld de,$5901
    ld bc,511
    ld (hl),63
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
    ld a,(cursor_y)
    cp 8
    jr c,glyph_visible
    pop af
    ret
glyph_visible:
    pop af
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
    db 0
local_title:
    db 77,70,83,32,80,65,82,84,73,84,73,79,78,83,32,80,65,71,69,32,0
disk_title:
    db 84,82,68,32,67,79,76,76,69,67,84,73,79,78,32,80,65,71,69,32,0
scan_label:
    db 32,73,83,58,0
columns:
    db 13,35,32,84,89,32,78,65,77,69,32,32,32,83,84,65,82,84,32,32,32,32,83,69,67,84,79,82,83,13,0
help:
    db 49,45,52,32,79,80,69,78,32,78,47,80,32,80,65,71,69,32,82,47,48,32,66,65,67,75,32,81,13,82,69,65,68,32,79,78,76,89,32,72,69,88,32,76,66,65,32,47,32,53,49,50,66,32,67,79,85,78,84,0
msg_error:
    db 77,70,83,32,82,69,65,68,32,69,82,82,79,82,58,32,0
error_ata:
    ld a,$e1
    jp finish
error_mbr:
    ld a,$e2
    jp finish
error_bounds:
    ld a,$e4
    jp finish
error_collection:
    ld a,$e5
    jp finish
error_disk:
    ld a,$e6
finish:
    ld ($4c00),a
    push af
    call clear
    ld hl,msg_error
    call puts
    pop af
    call hex8
    ld hl,exit_help
    call puts
error_release:
    ld bc,$00fe
    in a,(c)
    and 31
    cp 31
    jr nz,error_release
error_wait:
    ld bc,$fbfe
    in a,(c)
    bit 0,a
    jr nz,error_wait
    jp return_menu
exit_help:
    db 13,81,32,69,88,73,84,0

; Load 4-byte start and 4-byte length from MBR (contiguous).

local_end:
 pad $5400
load_span:
    ld de,span_start
    ld bc,8
    ldir
    ret
; MFS descriptor address from +1, length from +6 (skip byte+5).
load_descriptor_span:
    ld de,span_start
    ld bc,4
    ldir
    inc hl
    ld bc,4
    ldir
    ret

; Verify length >0 and [start,end) inside [range_lo,range_hi).
; 32-bit unsigned addition and comparisons, carry on invalid.
verify_span:
    ld hl,(span_len)
    ld de,(span_len+2)
    ld a,h
    or l
    or d
    or e
    jr z,span_bad
    ld bc,(span_start)
    add hl,bc
    ex de,hl
    ld bc,(span_start+2)
    adc hl,bc
    jr c,span_bad
    ld (span_end),de
    ld (span_end+2),hl
    ld hl,(span_start)
    ld bc,(range_lo)
    or a
    sbc hl,bc
    ld hl,(span_start+2)
    ld bc,(range_lo+2)
    sbc hl,bc
    jr c,span_bad
    ld hl,(range_hi)
    ld bc,(span_end)
    or a
    sbc hl,bc
    ld hl,(range_hi+2)
    ld bc,(span_end+2)
    sbc hl,bc
    jr c,span_bad
    or a
    ret
span_bad:
    scf
    ret

; Require two index sectors; set child range [start+2,span_end).
index_limits:
    ld hl,(span_start)
    ld de,(span_start+2)
    ld bc,2
    add hl,bc
    jr nc,index_add
    inc de
index_add:
    ld (range_lo),hl
    ld (range_lo+2),de
    ld hl,(span_end)
    ld (range_hi),hl
    ld hl,(span_end+2)
    ld (range_hi+2),hl
    ld hl,(range_hi)
    ld bc,(range_lo)
    or a
    sbc hl,bc
    ld hl,(range_hi+2)
    ld bc,(range_lo+2)
    sbc hl,bc
    ret

; Read 2 consecutive sectors at span_start into BC.
read_pair:
    ld hl,(span_start)
    ld de,(span_start+2)
    call checked_read
    ret c
    inc hl
    ld a,h
    or l
    jr nz,read_next
    inc de
read_next:
    inc b
    inc b
    jp checked_read
; Reject LBA >= IDENTIFY capacity. Preserve BC/DE/HL. Driver checks LBA28.
checked_read:
    push hl
    push bc
    ld bc,(capacity)
    or a
    sbc hl,bc
    ld h,d
    ld l,e
    ld bc,(capacity+2)
    sbc hl,bc
    pop bc
    pop hl
    jr nc,span_bad
    jp ata_read

capacity:
    dw 0
    dw 0
range_lo:
    dw 0
    dw 0
range_hi:
    dw 0
    dw 0
span_start:
    dw 0
    dw 0
span_len:
    dw 0
    dw 0
span_end:
    dw 0
    dw 0

; NemoIDE single-sector LBA28 read/write driver, derived from Lab04 read-only. DE:HL = LBA, BC = destination (512 bytes).
; Preserves BC/DE/HL. Carry = invalid address, device error or timeout.
; Caller must provide a writable 512-byte buffer, prevent paging/IRQ reentry.
ata_read:
    LD A,$20
    JR ata_command
; IDENTIFY DEVICE, destination BC. DE:HL must be 0.
ata_identify:
    LD A,$EC
    JR ata_command
ata_write:
    LD A,$30
ata_command:
    LD (ata_cmd),A
    PUSH BC
    PUSH DE
    PUSH HL
    LD A,D
    AND $F0
    JP NZ,ata_bad
    LD (ata_dest),BC
    LD A,D
    OR $E0
    LD BC,$80D0
    OUT (C),A
    LD BC,$80F0
    ; 4 status reads after drive selection (minimum settling delay).
    IN A,(C)
    IN A,(C)
    IN A,(C)
    IN A,(C)
    PUSH DE
    LD DE,0
ata_ready:
    IN A,(C)
    CP $FF
    JR Z,ata_not_ready
    BIT 7,A
    JR NZ,ata_wait_ready
    BIT 3,A
    JR NZ,ata_not_ready
    BIT 6,A
    JR NZ,ata_ready_ok
ata_wait_ready:
    DEC DE
    LD A,D
    OR E
    JR NZ,ata_ready
ata_not_ready:
    POP DE
    JR ata_bad
ata_ready_ok:
    POP DE
    LD A,(ata_cmd)
    CP $EC
    JR Z,ata_issue
    LD BC,$8050
    LD A,1
    OUT (C),A
    LD BC,$8070
    LD A,L
    OUT (C),A
    LD BC,$8090
    LD A,H
    OUT (C),A
    LD BC,$80B0
    LD A,E
    OUT (C),A
ata_issue:
    LD BC,$80F0
    LD A,(ata_cmd)
    OUT (C),A
    IN A,(C)
    IN A,(C)
    IN A,(C)
    IN A,(C)
    LD DE,0
ata_poll:
    IN A,(C)
    CP $FF
    JR Z,ata_bad
    BIT 7,A
    JR NZ,ata_wait
    BIT 5,A
    JR NZ,ata_bad
    BIT 0,A
    JR NZ,ata_bad
    BIT 3,A
    JR NZ,ata_transfer
ata_wait:
    DEC DE
    LD A,D
    OR E
    JR NZ,ata_poll
ata_bad:
    SCF
    JR ata_exit
ata_transfer:
    LD A,(ata_cmd)
    CP $30
    JR Z,ata_write_transfer
    LD HL,(ata_dest)
    LD D,0
ata_word:
    LD BC,$8010
    IN A,(C)
    LD (HL),A
    INC HL
    LD BC,$8011
    IN A,(C)
    LD (HL),A
    INC HL
    DEC D
    JR NZ,ata_word
    JR ata_complete_setup
ata_write_transfer:
    LD HL,(ata_dest)
    LD D,0
ata_write_word:
    INC HL
    LD A,(HL)
    LD BC,$8011
    OUT (C),A
    DEC HL
    LD A,(HL)
    LD BC,$8010
    OUT (C),A
    INC HL
    INC HL
    DEC D
    JR NZ,ata_write_word
ata_complete_setup:
    LD BC,$80F0
    LD DE,0
ata_complete:
    IN A,(C)
    CP $FF
    JR Z,ata_bad
    BIT 7,A
    JR NZ,ata_wait_end
    AND $29 ; DF, DRQ, ERR must all be clear
    JR NZ,ata_bad
    OR A
    JR ata_exit
ata_wait_end:
    DEC DE
    LD A,D
    OR E
    JR NZ,ata_complete
    JR ata_bad
ata_exit:
    POP HL
    POP DE
    POP BC
    RET
ata_dest:
    DW 0
ata_cmd:
    DB 0
