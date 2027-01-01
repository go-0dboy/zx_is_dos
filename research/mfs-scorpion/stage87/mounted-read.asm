; Lab87 proof only. #3D13 C=5/6 table hooks. Caller must reserve #8400-#8B3F
; and a separate stack; only destinations #9000..#BFFF supported.
; No writes to disk, no paging; test ROM must not be flashed.
org $0af7
read_entry:
    xor a
    jr enter
write_entry:
    ld a,1
enter:
    ld ($8a00),a
    push af
    push bc
    push de
    push hl
    ld ($8a02),hl
    ld ($8a04),de
    ld a,b
    ld ($8a06),a
    ld a,($5cf6)
    cp 4
    jp nc,denied
    ld ($8a07),a
    di
    ld hl,ram_source
    ld de,$8a20
    ld bc,ram_length
    ldir
    ld hl,2
    ld de,0
    call ata_read
    jp c,denied
    ld hl,($89fe)
    ld de,$4155
    or a
    sbc hl,de
    jp nz,denied
    ; MOA CRC, byte-index table, state D:E.
    ld hl,$8800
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
    ld hl,($89fc)
    or a
    sbc hl,de
    jp nz,denied
    ; drive record = table + 22*drive
    ld hl,$8800
    ld de,22
    ld a,($8a07)
    or a
    jr z,record
record_next:
    add hl,de
    dec a
    jr nz,record_next
record:
    ld a,(hl)
    or a
    jr nz,mounted
    ; Only a fully zero record is an unmounted drive.
    ld b,22
empty_check:
    ld a,(hl)
    or a
    jp nz,denied
    inc hl
    djnz empty_check
    pop hl
    pop de
    pop bc
    pop af
    or a
    ei
    jp z,$1e3d
    jp $1e4d
mounted:
    cp 1
    jp nz,denied
    inc hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    inc hl
    ld c,(hl)
    inc hl
    ld b,(hl)
    ld ($8a08),de
    ld ($8a0a),bc
    inc hl
    ld a,(hl)
    cp $80
    jp nz,denied
    inc hl
    ld a,(hl)
    cp 1
    jp nz,denied
    inc hl
    ld a,(hl)
    cp 5
    jp nz,denied
    inc hl
    ld a,(hl)
    inc hl
    or (hl)
    jp nz,denied
    ld a,($8a0b)
    and $f0
    jp nz,denied
    inc hl
    ld de,mount_names
    ld bc,12
    ldir
    ; C=6 is refused for mounted media; no write implementation.
    ld a,($8a00)
    or a
    jp nz,denied
    ; Sector input: D=logical track 0..159; E=zero-based sector 0..15.
    ld de,($8a04)
    ld a,d
    cp 160
    jp nc,denied
    ld a,e
    cp 16
    jp nc,denied
    ; logical index = track*16+sector, then validate count and destination.
    ld l,d
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld d,0
    add hl,de
    ld ($8a0c),hl
    ld a,($8a06)
    or a
    jp z,denied
    ld c,a
    ld b,0
    add hl,bc
    ld de,2560
    or a
    sbc hl,de
    jp z,dest_check
    jp nc,denied
dest_check:
    ld hl,($8a02)
    ld a,h
    cp $90
    jp c,denied
    ld a,($8a06)
    ld d,a
    ld e,0
    add hl,de
    jp c,denied
    ld de,$c000
    or a
    sbc hl,de
    jr z,validate
    jp nc,denied
validate:
    call validate_mount
    jp c,denied
    xor a
    ld (cache_valid),a
copy_loop:
    ld hl,($8a0c)
    ld a,l
    and 1
    ld ($8a0e),a
    jr z,read_new
    ld a,(cache_valid)
    or a
    jr nz,data_ready
read_new:
    srl h
    rr l
    inc hl
    ld bc,($8a08)
    ld de,($8a0a)
    add hl,bc
    jr nc,lba_ok
    inc de
lba_ok:
    call ata_read
    jp c,denied
    ld a,1
    ld (cache_valid),a
data_ready:
    ld hl,$8800
    ld a,($8a0e)
    or a
    jr z,copy_half
    inc h
copy_half:
    ld de,($8a02)
    ld bc,256
    ldir
    ld ($8a02),de
    ld hl,($8a0c)
    inc hl
    ld ($8a0c),hl
    ld hl,$8a06
    dec (hl)
    jr nz,copy_loop
    xor a
    jr finish
denied:
    ld a,7
finish:
    ld ($5d0f),a
    pop hl
    pop de
    pop bc
    pop af
    ei
    ret

ata_read:
    ; Driver is copied once on entry; it runs with DOS off in RAM,
    ; then re-enters DOS via the #3D8E trampoline.
    ld a,$20
    jr ata_go
ata_identify:
    ld a,$ec
    ld hl,0
    ld de,0
ata_go:
    ld (ata_command),a
    jp $8a20
