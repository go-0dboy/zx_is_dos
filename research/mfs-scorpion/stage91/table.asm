; Stream both halves of a 1024-byte index with the same sort/empty/found state.
; Save table LBA independently because scan_table may replace chosen_*.
scan_index:
    ld hl,(chosen_end)
    ld (range_hi),hl
    ld hl,(chosen_end+2)
    ld (range_hi+2),hl
    ld hl,(chosen_start)
    ld de,(chosen_start+2)
    ld (table_lba),hl
    ld (table_lba+2),de
    ld bc,2
    add hl,bc
    jr nc,table_no_carry
    inc de
table_no_carry:
    ld (range_lo),hl
    ld (range_lo+2),de
    ld hl,(range_hi)
    ld bc,(range_lo)
    or a
    sbc hl,bc
    ld hl,(range_hi+2)
    ld bc,(range_lo+2)
    sbc hl,bc
    jp c,invalid
    xor a
    ld (found),a
    ld (empty_seen),a
    ld hl,(table_lba)
    ld de,(table_lba+2)
    call ata_read
    ret c
    ld a,32
    ld (remaining),a
    call scan_sector
    ret c
    ld hl,(table_lba)
    ld de,(table_lba+2)
    inc hl
    ld a,h
    or l
    jr nz,second
    inc de
second:
    call ata_read
    ret c
    ; Original markers: root 54 AA, child 54 52 54 AA.
    ld hl,(buf_ptr)
    ld de,510
    add hl,de
    ld a,(hl)
    cp $54
    jp nz,invalid
    inc hl
    ld a,(hl)
    cp $aa
    jp nz,invalid
    ld a,(scan_mode)
    or a
    jr z,tail_ok
    dec hl
    dec hl
    ld a,(hl)
    cp $52
    jp nz,invalid
    dec hl
    ld a,(hl)
    cp $54
    jp nz,invalid
tail_ok:
    ld a,31
    ld (remaining),a
    call scan_sector
    ret c
    jp found_one
ata_read:
    ld bc,(buf_ptr)
    db $dd,$e5,$fd,$e5 ; preserve guest frame and context
    push hl
    push de
    ld hl,(capacity)
    push hl
    db $dd,$e1
    ld hl,(capacity+2)
    push hl
    db $fd,$e1
    pop de
    pop hl
    ld a,4
    call $3d8e
    db $fd,$e1,$dd,$e1
    ret
