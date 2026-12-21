; Runs within DOS bank 1; SP and all temporary stores in screen bitmap.
org $0af7
    ld sp,$5800
    ld de,$4c20
    ld hl,packed1
    call unpack
    ld hl,$38b9
    call unpack
    jp $4c20
; HL=stream, DE=output; zero ends each chunk. 1..127: literal count.
; 80..FF: length ((token>>3)&15)+3, 11-bit distance ((token&7)<<8)|next.
unpack:
    ld a,(hl)
    inc hl
    or a
    ret z
    bit 7,a
    jr nz,match
    ld c,a
    ld b,0
    ldir
    jr unpack
match:
    push af
    and 7
    ld b,a
    ld c,(hl)
    inc hl
    push hl
    ld h,d
    ld l,e
    or a
    sbc hl,bc
    pop bc
    pop af
    push bc
    rrca
    rrca
    rrca
    and 15
    add a,3
    ld c,a
    ld b,0
    ldir
    pop hl
    jr unpack
packed1:
