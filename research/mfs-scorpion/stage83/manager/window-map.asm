org $d620
build_map:
    xor a
    ld (row_count),a
    ld (record_index),a
    ld a,$ff
    call append_tag
    ld a,(level)
    or a
    ret z
    cp 1
    jr nz,local_map
    ld a,$fd
    jp append_tag
local_map:
    ld a,($8fe8)
    or a
    jp nz,plain_map
    ; Validate MFS bounds and all occupied extents before reporting gaps.
    ld hl,($8c18)
    ld de,($8c1a)
    ld bc,($8c1c)
    add hl,bc
    ex de,hl
    ld bc,($8c1e)
    adc hl,bc
    jp c,plain_map
    ld (bound+2),hl
    ld (bound),de
    ld hl,($8c18)
    ld de,($8c1a)
    ld bc,2
    add hl,bc
    ex de,hl
    ld bc,0
    adc hl,bc
    jp c,plain_map
    ld (prev+2),hl
    ld (prev),de
    ld a,($920b)
    or a
    jr nz,finish_gaps
gap_scan:
    ld a,(record_index)
    call record_ptr
    ld a,(hl)
    or a
    jr z,gap_next
    inc hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    inc hl
    ld c,(hl)
    inc hl
    ld b,(hl)
    ld (start),de
    ld (start+2),bc
    ; free interval = start - prev, require no overlap/underflow.
    call gap_length
    jp c,plain_map
    call maybe_gap
    ld a,(record_index)
    call record_ptr
    ld de,6
    add hl,de
    ld e,(hl)
    inc hl
    ld d,(hl)
    inc hl
    ld c,(hl)
    inc hl
    ld b,(hl)
    ld a,b
    or c
    or d
    or e
    jp z,plain_map
    ld hl,(start)
    add hl,de
    ld (prev),hl
    ld hl,(start+2)
    adc hl,bc
    jp c,plain_map
    ld (prev+2),hl
    ld hl,(bound)
    ld de,(bound+2)
    ld bc,(prev)
    or a
    sbc hl,bc
    ex de,hl
    ld bc,(prev+2)
    sbc hl,bc
    jp c,plain_map
    ld a,(record_index)
    call append_tag
gap_next:
    ld a,(record_index)
    inc a
    ld (record_index),a
    cp 63
    jr c,gap_scan
finish_gaps:
    ld hl,(bound)
    ld (start),hl
    ld hl,(bound+2)
    ld (start+2),hl
    call gap_length
    jr c,plain_map
    jp maybe_gap
; On any invalid geometry discard all tentative gap rows, keep only actual records.
plain_map:
    ld a,1
    ld (row_count),a
    xor a
    ld (record_index),a
plain_loop:
    ld a,(record_index)
    call record_ptr
    ld a,(hl)
    or a
    jr z,plain_next
    ld a,(record_index)
    call append_tag
plain_next:
    ld a,(record_index)
    inc a
    ld (record_index),a
    cp 63
    jr c,plain_loop
    ret
gap_length:
    ld hl,(start)
    ld bc,(prev)
    or a
    sbc hl,bc
    ld (gap),hl
    ld hl,(start+2)
    ld bc,(prev+2)
    sbc hl,bc
    ld (gap+2),hl
    ret
maybe_gap:
    ld hl,(gap)
    ld de,(gap+2)
    ld a,h
    or l
    or d
    or e
    ret z
    ld a,$fe
    call append_tag
    ex de,hl
    ld hl,gap
    ld bc,4
    ldir
    ld a,(row_count)
    dec a
    call gap_start_ptr
    ex de,hl
    ld hl,prev
    ld bc,4
    ldir
    ret
gap_start_ptr:
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    ld de,$8280
    add hl,de
    ret
append_tag:
    push af
    ld a,(row_count)
    call map_ptr
    pop af
    ld (hl),a
    inc hl
    ld a,(row_count)
    inc a
    ld (row_count),a
    ret
record_index:
    db 0
prev:
    dw 0
    dw 0
bound:
    dw 0
    dw 0
start:
    dw 0
    dw 0
gap:
    dw 0
    dw 0
