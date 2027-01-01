; Lab89 diagnostic: candidate resolution using the existing Lab87 MOA CRC and
; mount record checks. Not a live validated MFS path or a TR-DOS hook.
; A=drive (0..3), BC=explicit caller-owned 512-byte workspace.
; A=0 CY=0 mounted candidate, DE:HL=absolute header LBA; A=4 CY=0 empty.
; A=1 invalid argument, 2 ATA error, 3 profile error, 5 invalid metadata; CY=1.
; IX/IY/SP/IFF preserved. No persistent RAM or CMOS. Workspace dirty on error.
org $3a00
select:
    db $dd,$e5
    push af
    push bc
    db $dd,$21,0,0,$dd,$39 ; ix=sp
    cp 4
    jp nc,bad
    ld h,b
    ld l,c
    ld a,h
    cp $40
    jp c,bad
    ld de,511
    add hl,de
    jp c,bad
    push hl
    ld de,$5cbf
    or a
    sbc hl,de
    pop hl
    jr c,guard_stack
    ld a,b
    cp $5c
    jp c,bad
    jr nz,guard_stack
    ld a,c
    cp $c2
    jp c,bad
guard_stack:
    ; Guard the entire workspace against the selector and nested transport.
    push hl
    db $dd,$e5
    pop hl
    ld de,128
    or a
    sbc hl,de
    ld a,h
    cp $40
    jr nc,low_ok
    pop hl
    jp bad
low_ok:
    ex de,hl
    pop hl
    or a
    sbc hl,de
    jr c,read_sector
    db $dd,$e5
    pop hl
    ld de,8
    add hl,de
    jp c,bad
    or a
    sbc hl,bc
    jp nc,bad
read_sector:
    ld de,0
    ld hl,2
    ld a,2
    call $0af7
    jp c,done
    ; CRC over 508 bytes, inherited from Lab87. HL=workspace.
    db $dd,$6e,0,$dd,$66,1
    ld de,$ffff
    ld bc,508
crc_loop:
    ld a,(hl)
    xor e
    push hl
    push bc
    ld l,a
    ld h,0
    ld bc,$38b9
    add hl,bc
    ld a,(hl)
    xor d
    ld e,a
    inc hl
    ld d,(hl)
    pop bc
    pop hl
    inc hl
    dec bc
    ld a,b
    or c
    jr nz,crc_loop
    ld a,(hl)
    cp e
    jr nz,invalid
    inc hl
    ld a,(hl)
    cp d
    jr nz,invalid
    inc hl
    ld a,(hl)
    cp $55
    jr nz,invalid
    inc hl
    ld a,(hl)
    cp $41
    jr nz,invalid
    ; original 22-byte mount record, same offsets as Lab02/Lab87.
    db $dd,$6e,0,$dd,$66,1
    ld de,22
    db $dd,$7e,3
    or a
    jr z,record
each:
    add hl,de
    dec a
    jr nz,each
record:
    ld a,(hl)
    or a
    jr nz,mounted
    ld b,22
empty:
    ld a,(hl)
    or a
    jr nz,invalid
    inc hl
    djnz empty
    ld a,4
    or a
    jr done
mounted:
    cp 1
    jr nz,invalid
    inc hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    inc hl
    ld c,(hl)
    inc hl
    ld b,(hl)
    ld a,b
    and $f0
    jr nz,invalid
    ld a,b
    or c
    or d
    or e
    jr z,invalid
    inc hl
    ld a,(hl)
    cp $80
    jr nz,invalid
    inc hl
    ld a,(hl)
    cp 1
    jr nz,invalid
    inc hl
    ld a,(hl)
    cp 5
    jr nz,invalid
    inc hl
    ld a,(hl)
    inc hl
    or (hl)
    jr nz,invalid
    ; Result header LBA DE:HL, not authorization for any data read.
    ex de,hl
    ld d,b
    ld e,c
    xor a
    jr done
invalid:
    ld a,5
    scf
    jr done
bad:
    ld a,1
    scf
done:
    pop bc
    pop bc
    db $dd,$e1
    ret
