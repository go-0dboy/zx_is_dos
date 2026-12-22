org $bd00
    jp find_gap
    jp filter_list
    jp check_resume
find_gap:
    ld a,($4705)
    or a
    ret z
    cp 2
    jr z,min_gap
    ld hl,(@gap_ptr@)
    ld a,h
    or l
    ret nz
    ld a,($4705)
    cp 3
    jr nz,min_gap
    ld hl,@range_lo@
    ld de,$4720
    call compare4
    ret nz
    ld hl,@span_start@
    call compare4
    ret nz
min_gap:
    ld hl,(@range_lo@+2)
    ld a,h
    or l
    jr nz,min_ok
    ld a,(@range_lo@+1)
    cp 4
    ret c
min_ok:
    ld hl,(@range_lo@)
    ld bc,(@request_len@)
    add hl,bc
    ld (@new_end@),hl
    ld hl,(@range_lo@+2)
    ld bc,(@request_len@+2)
    adc hl,bc
    ret c
    ld (@new_end@+2),hl
    ld hl,(@span_start@)
    ld bc,(@new_end@)
    or a
    sbc hl,bc
    ld hl,(@span_start@+2)
    ld bc,(@new_end@+2)
    sbc hl,bc
    ret c
    ld a,($4705)
    cp 2
    jr z,add_gap
    ld hl,(@range_lo@)
    ld (@new_start@),hl
    ld hl,(@range_lo@+2)
    ld (@new_start@+2),hl
    ld hl,(@scan_ptr@)
    ld (@gap_ptr@),hl
    ret
compare4:
    ld b,4
cmp_loop:
    ld a,(de)
    cp (hl)
    ret nz
    inc hl
    inc de
    djnz cmp_loop
    ret
add_gap:
    ld a,($8200)
    call entry_ptr
    ex de,hl
    ld hl,@range_lo@
    ld bc,4
    ldir
    ld hl,@span_start@
    ld bc,4
    ldir
    ld hl,$8200
    inc (hl)
    ld hl,(@scan_ptr@)
    bit 1,h
    ret nz
    ld hl,$820e
    inc (hl)
    ret
; If empty slot is in second sector, only gaps in that sector may be used.
filter_list:
    ld hl,(@new_ptr@)
    bit 1,h
    ret z
    ld a,($820e)
    ld b,a
    ld a,($8200)
    sub b
    ld ($8200),a
    ret z
    ld a,b
    call entry_ptr
    ld de,$8000
    ld a,($8200)
    add a,a
    add a,a
    ld c,a
    ld b,0
    sla c
    rl b
    ldir
    ret
entry_ptr:
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    ld de,$8000
    add hl,de
    ret
invoke_gap:
    ld a,($ae24)
    ld ($4705),a
    ld a,($4716)
    or a
    jr nz,invoke_done
    ld hl,$aa50
    ld de,$4718
    ld bc,8
    ldir
    ld a,($ae24)
    cp 3
    jr nz,invoke_done
    ld hl,$8204
    ld de,$4720
    ld bc,8
    ldir
invoke_done:
    jp $4000
return_gap:
    ld a,($ae24)
    cp 2
    jp nz,$a8cd
    ld a,($4700)
    cp $a6
    jp nz,$a8cd
    ld sp,$b000
    xor a
    ld ($8201),a
show_list:
    call $8f29
    ld hl,header
    call $8f58
    xor a
    ld ($8202),a
list_row:
    ld a,($8202)
    ld b,a
    ld a,($8201)
    add a,b
    ld b,a
    ld a,($8200)
    cp b
    jr z,list_footer
    ld a,($8202)
    add a,49
    call $8f9f
    ld a,32
    call $8f9f
    ld a,b
    call entry_ptr
    call $8f7b
    push hl
    ld hl,separator
    call $8f58
    pop hl
    ld de,4
    add hl,de
    call $8f7b
    ld hl,newline
    call $8f58
    ld hl,$8202
    inc (hl)
    ld a,(hl)
    cp 4
    jr c,list_row
list_footer:
    ld a,($8200)
    or a
    jr nz,has_ranges
    ld hl,none
    call $8f58
has_ranges:
    ld hl,footer
    call $8f58
list_wait:
    call $a9dc
    cp 113
    jp z,$8c20
    cp 110
    jr z,next_page
    cp 112
    jr z,prev_page
    sub 49
    cp 4
    jr nc,list_wait
    ld b,a
    ld a,($8201)
    add a,b
    ld b,a
    ld a,($8200)
    cp b
    jr z,list_wait
    jr c,list_wait
    ld a,b
    call entry_ptr
    ld de,$8204
    ld bc,8
    ldir
    ld a,3
    ld ($ae24),a
    jp $a89c
next_page:
    ld a,($8201)
    add a,4
    ld b,a
    ld a,($8200)
    cp b
    jr z,list_wait
    jr c,list_wait
    ld a,b
    ld ($8201),a
    jr show_again
prev_page:
    ld a,($8201)
    or a
    jr z,list_wait
    sub 4
    ld ($8201),a
show_again:
    jp show_list
header:
    db 70,82,69,69,32,82,65,78,71,69,83,32,40,76,66,65,32,72,69,88,41,13,0
separator:
    db 32,45,32,0
newline:
    db 13,0
none:
    db 78,79,32,70,73,84,84,73,78,71,32,82,65,78,71,69,13,0
footer:
    db 13,78,32,78,69,88,84,32,80,32,80,82,69,86,32,81,32,67,65,78,67,69,76,13,49,45,52,32,83,69,76,69,67,84,0

; The candidate extent cannot wrap. Only its first two sectors are metadata.
check_resume:
    ld a,($4702)
    cp 1
    jp nz,@error_nonzero@
    ld hl,(@iter_lba@)
    ld bc,(@new_start@)
    or a
    sbc hl,bc
    push hl
    ld hl,(@iter_lba@+2)
    ld bc,(@new_start@+2)
    sbc hl,bc
    ld a,h
    or l
    jp nz,@error_nonzero@
    pop hl
    ld a,h
    or a
    jp nz,@error_nonzero@
    ld a,l
    cp 2
    jp nc,@error_nonzero@
    add a,a
    add a,$4c
    ld h,a
    ld l,0
    ld de,$5000
    ld bc,512
resume_compare:
    ld a,(de)
    cp (hl)
    jp nz,@error_nonzero@
    inc hl
    inc de
    dec bc
    ld a,b
    or c
    jr nz,resume_compare
    ret
pick_trd:
    cp 104
    jr nz,normal_i
    ld a,2
    ld ($ae24),a
    jp $a837
normal_i:
    cp 105
    jp z,$a82d
    jp $a813
confirm_type:
    ld a,($aa32)
    cp 1
    ld hl,$aae4
    ret z
    jp $ae18
