; Standalone new-container overlay, same screen-only ABI as Lab24.
; #4704=59 to arm. #4700 status, #4701 verified writes.
; Never use on a disk with existing data. Does not certify entire disk blank.
org $4000
    di
    ld sp,$5800
    xor a
    ld ($4700),a
    ld ($4701),a
    ld hl,0
    ld de,0
    ld bc,$4800
    call ata_identify
    jp c,err_ata
    ld a,($4863)
    bit 1,a
    jp z,err_geo
    ld hl,($480c)
    ld a,h
    or a
    jp nz,err_geo
    ld a,l
    cp 32
    jr z,spt_ok
    cp 63
    jp nz,err_geo
spt_ok:
    ld (root),hl
    ld hl,($4878)
    ld de,($487a)
    ld (capacity),hl
    ld (capacity+2),de
    ld a,d
    and $f0
    jp nz,err_geo
    ld bc,(root)
    or a
    sbc hl,bc
    ex de,hl
    ld bc,0
    sbc hl,bc
    jp c,err_geo
    ld (size+2),hl
    ex de,hl
    ld a,h
    and $f8
    ld h,a
    ld l,0
    ld (size),hl
    or a
    ld a,h
    or l
    or d
    or e
    jp z,err_geo
    ; Check root, service sectors and LBA0 independently. Fail closed.
    ld hl,0
    call zero_sector
    jp c,err_dirty
    ld hl,2
    call zero_sector
    jp c,err_dirty
    ld hl,58
    call zero_sector
    jp c,err_dirty
    ld hl,(root)
    call zero_sector
    jp c,err_dirty
    ld hl,(root)
    inc hl
    call zero_sector
    jp c,err_dirty
    ld a,($4704)
    cp $59
    jp nz,preflight
    ; Publish only the MBR, as ProfROM does when creating a container.
    ; #4800 contains zero sector; build one first primary entry.
    ld hl,(root)
    ld a,l
    ld ($49c0),a
    ld ($49c6),hl
    ld a,$53
    ld ($49c2),a
    ld hl,(capacity)
    dec hl
    ld a,l
    and $fe
    ld ($49c4),a
    ld a,h
    ld ($49c5),a
    ld hl,(size)
    ld ($49ca),hl
    ld hl,(size+2)
    ld ($49cc),hl
    ld hl,$aa55
    ld ($49fe),hl
    ld hl,0
    ld de,0
    ld bc,$4800
    call ata_write
    jp c,err_ata
    ld bc,$4a00
    call checked_read
    jp c,err_ata
    ld hl,$4800
    ld de,$4a00
    ld bc,512
compare_loop:
    ld a,(de)
    cp (hl)
    jp nz,err_verify
    inc hl
    inc de
    dec bc
    ld a,b
    or c
    jr nz,compare_loop
    ld a,1
    ld ($4701),a
    ld a,$a5
    jr done
preflight:
    ld a,$a6
    jr done
err_ata:
    ld a,$e1
    jr done
err_geo:
    ld a,$e3
    jr done
err_dirty:
    ld a,$ec
    jr done
err_verify:
    ld a,$e9
done:
    ld ($4700),a
    halt
zero_sector:
    ld de,0
    ld bc,$4800
    call checked_read
    ret c
    ld hl,$4800
    ld bc,512
zero_loop:
    ld a,(hl)
    or a
    jr nz,dirty
    inc hl
    dec bc
    ld a,b
    or c
    jr nz,zero_loop
    ret
dirty:
    scf
    ret
root:
    dw 0
size:
    dw 0
    dw 0
