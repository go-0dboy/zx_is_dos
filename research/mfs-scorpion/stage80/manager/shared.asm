; Lab55 shared strict MBR discovery. #8800..89ff scratch (existing browser read buffer).
; Success CY=0 with chosen MFS span in common state. Failure CY=1, A=E1/E2/E4.
; DI, no page switching, no write commands. Shared scratch #4740..474d.
org shared_base
scan_mbr:
    ld hl,0
    ld d,h
    ld e,l
    ld bc,$8800
    call ata_identify_geometry
    jp c,mbr_error_ata
    ; Word 83 high byte must be saved before the MBR read reuses #8800.
    ld a,($88a7)
    ld ($474d),a
    ld a,($88d5) ; IDENTIFY word106 high byte
    and $d0
    cp $50
    jp z,mbr_error_ata
    ld a,($8863)
    bit 1,a
    jp z,mbr_error_ata
    ld hl,($8878)
    ld de,($887a)
    ld (capacity),hl
    ld (capacity+2),de
    ; Conservative LBA28 profile, reject capacity outside the 28-bit address space.
    ld a,d
    cp $10
    jp nc,mbr_error_bounds
    or e
    or h
    or l
    jp z,mbr_error_bounds
    ld hl,0
    ld d,h
    ld e,l
    ld bc,$8800
    call checked_read
    jp c,mbr_error_ata
    ld hl,($89fe)
    ld de,$aa55
    or a
    sbc hl,de
    jp nz,mbr_error_mbr
    ; Validate all nonempty MBR primary entries in increasing, nonoverlapping order.
    ; Known MFS profile starts at >=32; allow only 53h or FAT32 0Bh/0Ch.
    ld hl,32
    ld (range_lo),hl
    ld hl,0
    ld (range_lo+2),hl
    ld hl,(capacity)
    ld (range_hi),hl
    ld hl,(capacity+2)
    ld (range_hi+2),hl
    ld hl,$89be
    ld (scan_ptr),hl
    ld a,4
    ld (remaining),a
    xor a
    ld (found),a
mbr_loop:
    ld hl,(scan_ptr)
    ld a,(hl)
    or a
    jr z,mbr_flag_ok
    cp $80
    jr nz,mbr_error_mbr
mbr_flag_ok:
    ld de,4
    add hl,de
    ld a,(hl)
    or a
    jr z,mbr_next
    ld (entry_type),a
    cp $53
    jr z,mbr_type_ok
    cp $0b
    jr z,mbr_type_ok
    cp $0c
    jr nz,mbr_error_mbr
mbr_type_ok:
    ld de,4
    add hl,de
    call load_span
    call verify_span
    jr c,mbr_error_bounds
    call advance_range
    ld a,(entry_type)
    cp $53
    jr nz,mbr_next
    ld a,(found)
    or a
    jr nz,mbr_error_mbr
    call save_chosen
mbr_next:
    call next_descriptor
    ld hl,remaining
    dec (hl)
    jr nz,mbr_loop
    ld a,(found)
    or a
    jr z,mbr_error_mbr
    call restore_chosen
    jp check_mfs_root
mbr_error_ata:
    ld a,$e1
    scf
    ret
mbr_error_bounds:
    ld a,$e4
    scf
    ret
mbr_error_mbr:
    ld a,$e2
    scf
    ret
advance_range:
    ld hl,(span_end)
    ld (range_lo),hl
    ld hl,(span_end+2)
    ld (range_lo+2),hl
    ret
save_chosen:
    ld hl,span_start
    ld de,chosen_start
    ld bc,4
    ldir
    ld hl,span_end
    ld c,4
    ldir
    ld a,1
    ld (found),a
    ret
restore_chosen:
    ld hl,chosen_start
    ld de,span_start
    ld bc,4
    ldir
    ld de,span_end
    ld c,4
    ldir
    ret



; A = descriptor type; Z only for the four permitted active root types.
root_type_allowed:
    cp 1
    ret z
    cp 3
    ret z
    cp $83
    ret z
    cp 4
    ret

; HL/DE equal-length sequences, BC >0. Stop at the first mismatch, Z on full match.
compare_bytes:
    ld a,(de)
    cp (hl)
    ret nz
    inc hl
    inc de
    dec bc
    ld a,b
    or c
    jr nz,compare_bytes
    ret

; HL start, BC >0. Test all bytes without modifying memory.
zero_bytes:
    ld a,c
    or a
    ld a,b
    ld b,c
    ld c,a
    jr z,zero_page
    inc c
zero_page:
    ld a,(hl)
    or a
    ret nz
    inc hl
    djnz zero_page
    dec c
    jr nz,zero_page
    ret

; Advance 16-byte descriptor pointer. Both scanners share scratch, but
; maintain independent policy and counters.
next_descriptor:
    ld hl,(scan_ptr)
    ld de,16
    add hl,de
    ld (scan_ptr),hl
    ret
