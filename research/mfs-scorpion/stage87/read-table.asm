; chosen span must contain both table sectors; read into dedicated #8400..87FF.
read_table:
    ld hl,(chosen_end)
    ld (range_hi),hl
    ld hl,(chosen_end+2)
    ld (range_hi+2),hl
    ld hl,(chosen_start)
    ld de,(chosen_start+2)
    push hl
    push de
    ld bc,2
    add hl,bc
    jr nc,table_no_carry
    inc de
table_no_carry:
    ld (range_lo),hl
    ld (range_lo+2),de
    ; Compare end >= start+2.
    ld hl,(range_hi)
    ld bc,(range_lo)
    or a
    sbc hl,bc
    ld hl,(range_hi+2)
    ld bc,(range_lo+2)
    sbc hl,bc
    pop de
    pop hl
    jp c,invalid
    push hl
    push de
    call ata_read
    pop de
    pop hl
    ret c
    push hl
    push de
    ld hl,$8800
    ld de,$8400
    ld bc,512
    ldir
    pop de
    pop hl
    inc hl
    ld a,h
    or l
    jr nz,second_table
    inc de
second_table:
    call ata_read
    ret c
    ld hl,$8800
    ld de,$8600
    ld bc,512
    ldir
    or a
    ret
