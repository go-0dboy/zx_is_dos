; RAM gateway: M1 above #3FFF leaves DOS; #3Dxx M1 re-enters.
; A CALL from ROM leaves its return address on stack. Preserve carry on JP.
org $8a20
    call read_core
    jp $3d8e
; Read exactly one 512-byte ATA sector into #8800. DE:HL=LBA28.
; Finite wait, no device feature override, no write command. Derived from Lab85.
read_core:
    ld a,d
    and $f0
    jr nz,ata_bad_near
    ld a,d
    or $e0
    ld bc,$80d0
    out (c),a
    ld bc,$80f0
    in a,(c)
    in a,(c)
    in a,(c)
    in a,(c)
    push de
    ld de,0
ata_ready:
    in a,(c)
    cp $ff
    jr z,ata_not_ready
    bit 7,a
    jr nz,ata_ready_wait
    bit 3,a
    jr nz,ata_not_ready
    bit 6,a
    jr nz,ata_ready_ok
ata_ready_wait:
    dec de
    ld a,d
    or e
    jr nz,ata_ready
ata_not_ready:
    pop de
ata_bad_near:
    scf
    ret
ata_ready_ok:
    pop de
    ld a,($8b00)
    cp $ec
    jr z,ata_issue
    ld bc,$8050
    ld a,1
    out (c),a
    ld bc,$8070
    ld a,l
    out (c),a
    ld bc,$8090
    ld a,h
    out (c),a
    ld bc,$80b0
    ld a,e
    out (c),a
ata_issue:
    ld bc,$80f0
    ld a,($8b00)
    out (c),a
    in a,(c)
    in a,(c)
    in a,(c)
    in a,(c)
    ld de,0
ata_poll:
    in a,(c)
    cp $ff
    jr z,ata_bad
    bit 7,a
    jr nz,ata_wait
    bit 5,a
    jr nz,ata_bad
    bit 0,a
    jr nz,ata_bad
    bit 3,a
    jr nz,ata_transfer
ata_wait:
    dec de
    ld a,d
    or e
    jr nz,ata_poll
ata_bad:
    scf
    ret
ata_transfer:
    ld hl,$8800
    ld d,0
ata_word:
    ld bc,$8010
    in a,(c)
    ld (hl),a
    inc hl
    ld bc,$8011
    in a,(c)
    ld (hl),a
    inc hl
    dec d
    jr nz,ata_word
    ld c,$f0
    ld de,0
ata_complete:
    in a,(c)
    cp $ff
    jr z,ata_bad
    bit 7,a
    jr nz,ata_wait_end
    and $69
    cp $40
    jr nz,ata_bad
    or a
    ret
ata_wait_end:
    dec de
    ld a,d
    or e
    jr nz,ata_complete
    jr ata_bad
