; Lab04, independent read-only MFS lookup; runs in fixed RAM, no ROM/RAM banking.
; Input #9002 drive index 0..3, #9003 logical track 0..159, #9004 sector 0..15. Status #9000 A5 = read completed (not filesystem validity).
; E1 ATA, E2 bad MBR, E3 mount/CRC, E4 bounds, E5 collection not found,
; E6 disk not found/malformed. #9001 checkpoint, outputs 9010/9020/9030/9040.
org $8000
    di
    ld sp,$bff0
    xor a
    ld ($9000),a
    ld a,1
    ld ($9001),a
    ld de,0
    ld hl,0
    ld bc,$a000
    call ata_identify
    jp c,error_ata
    ld a,($a063)
    bit 1,a
    jp z,error_ata
    ld hl,($a078)
    ld de,($a07a)
    ld (capacity),hl
    ld (capacity+2),de
    ld a,d
    or e
    or h
    or l
    jp z,error_ata
    ; MBR, first primary 53h partition only
    ld a,2
    ld ($9001),a
    ld de,0
    ld hl,0
    ld bc,$a200
    call checked_read
    jp c,error_ata
    ld hl,($a3fe)
    ld de,$aa55
    or a
    sbc hl,de
    jp nz,error_mbr
    ld hl,$a3be
    ld b,4
mbr_scan:
    push hl
    ld de,4
    add hl,de
    ld a,(hl)
    pop hl
    cp $53
    jr z,mbr_found
    ld de,16
    add hl,de
    djnz mbr_scan
    jp error_mbr
mbr_found:
    ld de,$9010
    ld bc,16
    ldir
    ; partition span: start >= 1, end <= device capacity
    ld hl,1
    ld (range_lo),hl
    ld hl,0
    ld (range_lo+2),hl
    ld hl,(capacity)
    ld (range_hi),hl
    ld hl,(capacity+2)
    ld (range_hi+2),hl
    ld hl,$9018
    call load_span
    call verify_span
    jp c,error_bounds
    call index_limits
    jp c,error_bounds
    ld bc,$a600
    call read_pair
    jp c,error_ata
    ld hl,($a9fe)
    ld de,$aa54
    or a
    sbc hl,de
    jp nz,error_collection
    ; read original Scorpion mount table at 2; verify MOA CRC.
    ld a,3
    ld ($9001),a
    ld de,0
    ld hl,2
    ld bc,$a400
    call checked_read
    jp c,error_ata
    call check_mount_crc
    jp c,error_mount
    ld hl,($a5fe)
    ld de,$4155
    or a
    sbc hl,de
    jp nz,error_mount
    ld a,($9002)
    cp 4
    jp nc,error_mount
    ld hl,$a400
    or a
    jr z,copy_mount
    ld b,a
    ld de,22
mount_offset:
    add hl,de
    djnz mount_offset
copy_mount:
    ld de,$9040
    ld bc,22
    ldir
    ld a,($9040)
    cp 1
    jp nz,error_mount
    ld hl,($9046)
    ld de,1281
    or a
    sbc hl,de
    jp nz,error_mount
    ld hl,($9048)
    ld a,h
    or l
    jp nz,error_mount
    ; find local collection by six-byte name in mount record
    ld a,4
    ld ($9001),a
    ld hl,$a600
    ld b,63
local_scan:
    push bc
    push hl
    ld a,(hl)
    cp 1
    jr nz,local_next
    ld de,10
    add hl,de
    ld de,$904a
    ld b,6
    call bytes_equal
    jr z,local_found
local_next:
    pop hl
    pop bc
    ld de,16
    add hl,de
    djnz local_scan
    jp error_collection
local_found:
    pop hl
    pop bc
    ld de,$9020
    ld bc,16
    ldir
    ld hl,$9021
    call load_descriptor_span
    ; bounds still MFS range (>= after local index, <= partition end)
    call verify_span
    jp c,error_bounds
    call index_limits
    jp c,error_bounds
    ld bc,$aa00
    call read_pair
    jp c,error_ata
    ld hl,($adfc)
    ld de,$5254
    or a
    sbc hl,de
    jp nz,error_disk
    ld hl,($adfe)
    ld de,$aa54
    or a
    sbc hl,de
    jp nz,error_disk
    ; match both mounted LBA and disk name. Do not rely on menu order.
    ld a,5
    ld ($9001),a
    ld hl,$aa00
    ld b,63
disk_scan:
    push bc
    push hl
    ld a,(hl)
    cp 1
    jr nz,disk_next
    inc hl
    ld de,$9041
    ld b,4
    call bytes_equal
    jr nz,disk_next
    ; bytes_equal advances neither pointer past the final matching byte.
    ; restart at descriptor +10, compare to mount's disk-name field.
    pop hl
    push hl
    ld de,10
    add hl,de
    ld de,$9050
    ld b,6
    call bytes_equal
    jr z,disk_found
disk_next:
    pop hl
    pop bc
    ld de,16
    add hl,de
    djnz disk_scan
    jp error_disk
disk_found:
    pop hl
    pop bc
    ld de,$9030
    ld bc,16
    ldir
    ld hl,($9036)
    ld de,1281
    or a
    sbc hl,de
    jp nz,error_disk
    ld hl,($9038)
    ld a,h
    or l
    jp nz,error_disk
    ld hl,$9031
    call load_descriptor_span
    call verify_span
    jp c,error_bounds
    ; TRD 80-track double-side: n=track*16+sector; ATA = header+1+n/2.
    ; Selected half copied to #B000 (always exactly 256 bytes).
    ld a,6
    ld ($9001),a
    ld a,($9003)
    cp 160
    jp nc,error_geometry
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld a,($9004)
    cp 16
    jp nc,error_geometry
    ld c,a
    ld b,0
    add hl,bc
    srl h
    rr l
    ld a,0
    jr nc,half_store
    inc a
half_store:
    ld ($9005),a
    inc hl
    ld bc,(span_start)
    add hl,bc
    ld de,(span_start+2)
    jr nc,service_address
    inc de
service_address:
    ld (service_lba),hl
    ld (service_lba+2),de
    ld bc,$ae00
    call checked_read
    jp c,error_ata
    ld hl,$ae00
    ld a,($9005)
    or a
    jr z,copy_half
    inc h
copy_half:
    ld de,$b000
    ld bc,256
    ldir
    ld a,$a5
    jp finish
error_geometry:
    ld a,$e7
    jp finish
error_ata:
    ld a,$e1
    jp finish
error_mbr:
    ld a,$e2
    jp finish
error_mount:
    ld a,$e3
    jp finish
error_bounds:
    ld a,$e4
    jp finish
error_collection:
    ld a,$e5
    jp finish
error_disk:
    ld a,$e6
finish:
    ld ($9000),a
    halt
    jp finish

; Compare B bytes from HL/DE, Z=equal; scratch AF/B/HL/DE.
bytes_equal:
    ld a,(de)
    cp (hl)
    ret nz
    inc hl
    inc de
    djnz bytes_equal
    xor a
    ret

; Load 4-byte start and 4-byte length from MBR (contiguous).
load_span:
    ld de,span_start
    ld bc,8
    ldir
    ret
; MFS descriptor address from +1, length from +6 (skip byte+5).
load_descriptor_span:
    ld de,span_start
    ld bc,4
    ldir
    inc hl
    ld bc,4
    ldir
    ret

; Verify length >0 and [start,end) inside [range_lo,range_hi).
; 32-bit unsigned addition and comparisons, carry on invalid.
verify_span:
    ld hl,(span_len)
    ld de,(span_len+2)
    ld a,h
    or l
    or d
    or e
    jr z,span_bad
    ld bc,(span_start)
    add hl,bc
    ex de,hl
    ld bc,(span_start+2)
    adc hl,bc
    jr c,span_bad
    ld (span_end),de
    ld (span_end+2),hl
    ld hl,(span_start)
    ld bc,(range_lo)
    or a
    sbc hl,bc
    ld hl,(span_start+2)
    ld bc,(range_lo+2)
    sbc hl,bc
    jr c,span_bad
    ld hl,(range_hi)
    ld bc,(span_end)
    or a
    sbc hl,bc
    ld hl,(range_hi+2)
    ld bc,(span_end+2)
    sbc hl,bc
    jr c,span_bad
    or a
    ret
span_bad:
    scf
    ret

; Require two index sectors; set child range [start+2,span_end).
index_limits:
    ld hl,(span_start)
    ld de,(span_start+2)
    ld bc,2
    add hl,bc
    jr nc,index_add
    inc de
index_add:
    ld (range_lo),hl
    ld (range_lo+2),de
    ld hl,(span_end)
    ld (range_hi),hl
    ld hl,(span_end+2)
    ld (range_hi+2),hl
    ld hl,(range_hi)
    ld bc,(range_lo)
    or a
    sbc hl,bc
    ld hl,(range_hi+2)
    ld bc,(range_lo+2)
    sbc hl,bc
    ret

; Read 2 consecutive sectors at span_start into BC.
read_pair:
    ld hl,(span_start)
    ld de,(span_start+2)
    call checked_read
    ret c
    inc hl
    ld a,h
    or l
    jr nz,read_next
    inc de
read_next:
    inc b
    inc b
    jp checked_read
; Reject LBA >= IDENTIFY capacity. Preserve BC/DE/HL. Driver checks LBA28.
checked_read:
    push hl
    push bc
    ld bc,(capacity)
    or a
    sbc hl,bc
    ld h,d
    ld l,e
    ld bc,(capacity+2)
    sbc hl,bc
    pop bc
    pop hl
    jr nc,span_bad
    jp ata_read

; Verified in Lab02: byte-indexed MOA table; input 508 bytes of mount sector.
check_mount_crc:
    ld hl,$a400
    ld de,$ffff
    ld bc,508
crc_loop:
    ld a,(hl)
    xor e
    push hl
    push bc
    ld c,a
    ld b,0
    ld hl,crc_table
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
    jr nz,crc_bad
    inc hl
    ld a,(hl)
    cp d
    jr nz,crc_bad
    or a
    ret
crc_bad:
    scf
    ret

capacity:
    dw 0
    dw 0
range_lo:
    dw 0
    dw 0
range_hi:
    dw 0
    dw 0
span_start:
    dw 0
    dw 0
span_len:
    dw 0
    dw 0
span_end:
    dw 0
    dw 0
service_lba:
    dw 0
    dw 0
