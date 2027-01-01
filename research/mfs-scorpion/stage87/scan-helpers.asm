save_unique:
    ld a,(found)
    or a
    jp nz,invalid
    inc a
    ld (found),a
    ld hl,span_start
    ld de,chosen_start
    ld bc,4
    ldir
    ld hl,span_end
    ld c,4
    ldir
    or a
    ret
found_one:
    ld a,(found)
    or a
    jp z,invalid
    ret
next_record:
    ld hl,(scan_ptr)
    ld de,16
    add hl,de
    ld (scan_ptr),hl
    ld hl,remaining
    dec (hl)
    ret
