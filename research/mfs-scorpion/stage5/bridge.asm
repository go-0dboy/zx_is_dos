; Lab05 experimental RAM bridge from #1E6D, A/B only, read-only.
; Incoming native ROM already pushed BC and HL; DE = track/sector.
; System variables / parser workspace reserved by harness.
pad $8700
bridge:
    di
    pop hl
    pop bc
    ld (bridge_dest),hl
    ld a,b
    ld (bridge_count),a
    ld a,($5cce)
    or a
    jp nz,bridge_denied
    ld a,b
    or a
    jp z,bridge_ok
    ; Entire destination span must lie within #6000..#7FFF.
    ld a,h
    cp $60
    jp c,bridge_denied
    cp $80
    jp nc,bridge_denied
    ld a,b
    cp 33
    jp nc,bridge_denied
    ld d,b
    ld e,0
    add hl,de
    ld de,$8000
    or a
    sbc hl,de
    jr c,bridge_range_ok
    jp nz,bridge_denied
bridge_range_ok:
    ld a,($5cf6)
    ld ($9002),a
    ld hl,($5cf4)
    ld a,h
    ld ($9003),a
    ld a,l
    ld ($9004),a
bridge_sector:
    call $8000
    cp $a5
    jr nz,bridge_fail
    ld hl,$b000
    ld de,(bridge_dest)
    ld bc,256
    ldir
    ld (bridge_dest),de
    ld hl,$9004
    inc (hl)
    ld a,(hl)
    cp 16
    jr nz,bridge_advance
    xor a
    ld (hl),a
    ld hl,$9003
    inc (hl)
bridge_advance:
    ld a,($9003)
    ld h,a
    ld a,($9004)
    ld l,a
    ld ($5cf4),hl
    ld hl,bridge_count
    dec (hl)
    jr nz,bridge_sector
bridge_ok:
    xor a
    ld ($5d0f),a
    ld a,$a5
    ld ($9100),a
    jp $3d30
bridge_denied:
    ld a,$e8
bridge_fail:
    ld ($9100),a
    ; map parser/guard failures to existing API error 6 (disk error)
    ld a,6
    ld ($5d0f),a
    jp $3d30
bridge_dest:
    dw 0
bridge_count:
    db 0
