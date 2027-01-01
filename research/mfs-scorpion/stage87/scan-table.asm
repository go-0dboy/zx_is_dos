; Full 63-slot table validation; no following stale or overlapping entries.
scan_table:
    ld hl,$8400
    ld (scan_ptr),hl
    ld a,63
    ld (remaining),a
    xor a
    ld (found),a
    ld (empty_seen),a
table_loop:
    ld hl,(scan_ptr)
    ld a,(hl)
    or a
    jp z,table_empty
    ld (entry_type),a
    ld a,(empty_seen)
    or a
    jp nz,invalid
    ld a,(entry_type)
    cp 1
    jr z,table_type
    ld a,(scan_mode)
    or a
    jp nz,invalid
    ld a,(entry_type)
    cp 3
    jr z,table_type
    cp $83
    jr z,table_type
    cp 4
    jp nz,invalid
table_type:
    inc hl
    ld de,span_start
    ld bc,4
    ldir
    inc hl
    ld c,4
    ldir
    call verify_span
    ret c
    ld a,(entry_type)
    cp 4
    jr z,table_service_ok
    ld hl,(span_start+2)
    ld a,h
    or l
    jr nz,table_service_ok
    ld hl,(span_start)
    ld de,59
    or a
    sbc hl,de
    jp c,invalid
table_service_ok:
    ld a,(scan_mode)
    or a
    jr z,test_name
    ; All child entries must be type01 with the established size 1281.
    ld hl,(span_len)
    ld de,1281
    or a
    sbc hl,de
    jp nz,invalid
    ld hl,(span_len+2)
    ld a,h
    or l
    jp nz,invalid
    ld hl,(scan_ptr)
    ld de,5
    add hl,de
    ld a,(hl)
    or a
    jp nz,invalid
test_name:
    ld hl,(scan_ptr)
    ld de,10
    add hl,de
    ld de,mount_names
    ld a,(scan_mode)
    or a
    jr z,name_ready
    ld de,mount_names+6
name_ready:
    ld b,6
    call compare_bytes
    jr nz,table_next
    ld a,(entry_type)
    cp 1
    jp nz,invalid
    ld a,(scan_mode)
    or a
    jr z,save_match
    ; Child must match both name and exact LBA from assignment.
    ld hl,span_start
    ld de,$8a08
    ld b,4
    call compare_bytes
    jp nz,invalid
save_match:
    call save_unique
    ret c
    jr table_next
table_empty:
    ld b,16
empty_loop:
    ld a,(hl)
    or a
    jp nz,invalid
    inc hl
    djnz empty_loop
    ld a,1
    ld (empty_seen),a
table_next:
    call next_record
    jp nz,table_loop
    jp found_one
compare_bytes:
    ld a,(de)
    cp (hl)
    ret nz
    inc hl
    inc de
    djnz compare_bytes
    ret
