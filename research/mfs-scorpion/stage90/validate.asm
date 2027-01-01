; Strict read-only MBR, root and collection path validation.
; Reuse the Lab85 sorted, non-overlapping span policy. Part A, placed after API.
validate_mount:
    ld bc,(buf_ptr)
    ld de,0
    ld hl,0
    ld a,3
    call $3d8e
    ret c
    ld hl,(buf_ptr)
    ld de,range_hi
    ld bc,4
    ldir
    ld hl,(range_hi)
    ld de,(range_hi+2)
    ld a,d
    cp $10
    jp nc,invalid
    or e
    or h
    or l
    jp z,invalid
    ld hl,0
    ld de,0
    call ata_read
    ret c
    ld hl,(buf_ptr)
    ld de,510
    add hl,de
    ld a,(hl)
    cp $55
    jp nz,invalid
    inc hl
    ld a,(hl)
    cp $aa
    jp nz,invalid
    ld hl,32
    ld (range_lo),hl
    ld hl,0
    ld (range_lo+2),hl
    ld hl,(buf_ptr)
    ld de,446
    add hl,de
    ld (scan_ptr),hl
    ld a,4
    ld (remaining),a
    xor a
    ld (found),a
mbr_loop:
    ld hl,(scan_ptr)
    ld a,(hl)
    or a
    jr z,mbr_flag
    cp $80
    jp nz,invalid
mbr_flag:
    ld de,4
    add hl,de
    ld a,(hl)
    or a
    jr z,mbr_next
    ld (entry_type),a
    cp $53
    jr z,mbr_type
    cp $0b
    jr z,mbr_type
    cp $0c
    jp nz,invalid
mbr_type:
    ld de,4
    add hl,de
    ld de,span_start
    ld bc,8
    ldir
    call verify_span
    ret c
    ld a,(entry_type)
    cp $53
    jr nz,mbr_next
    call save_unique
    ret c
mbr_next:
    call next_record
    jr nz,mbr_loop
    call found_one
    ret c
    ; Root cannot cover service sectors 57/58.
    ld hl,(chosen_start+2)
    ld a,h
    or l
    jr nz,root_service
    ld hl,(chosen_start)
    ld de,56
    or a
    sbc hl,de
    jr c,root_service
    ld de,3
    or a
    sbc hl,de
    jp c,invalid
root_service:
    xor a
    ld (scan_mode),a
    call scan_index
    ret c
    ld a,1
    ld (scan_mode),a
    jp scan_index
