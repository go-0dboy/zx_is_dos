; Lab79: original ProfROM type03/83 and MBR flag bit7, one active system.
; Invariant: root and MBR active status must agree. No implicit replacement.
; Root written/read back/flushed before MBR. Refuse unsupported durability.
org active_base
    jp toggle
    jp menu_command
    jp menu_type
    jp confirm_text
    jp boot_start
    jp boot_select
    jp boot_fail

toggle:
    ld a,(hl)
    cp 3
    jr z,valid_type
    cp $83
    jp nz,error_selection
valid_type:
    ld ($4738),a
    ld de,$4718
    ld bc,16
    call compare_bytes
    jp nz,error_selection
    ; The strict parent scan already validated unique MFS and root order.
    ; Count active records; keep only one. 63 slots and no disk I/O.
    ld hl,$4800
    ld b,63
    ld de,16
    ld c,0
active_scan:
    ld a,(hl)
    cp $83
    jr nz,active_next
    inc c
active_next:
    add hl,de
    djnz active_scan
    ld a,c
    cp 2
    jp nc,error_selection
    ld a,($4738)
    bit 7,a
    jr nz,active_count_ok
    ld a,c
    or a
    jp nz,error_selection
active_count_ok:
    ; MBR buffer still holds exact LBA0 from scan_mbr.
    call mbr_flag_ptr
    jp c,error_mbr
    ld ($4739),hl
    jr mbr_found
mbr_flag_ptr:
    ld hl,$89be
    ld b,4
find_mfs:
    ld de,4
    add hl,de
    ld a,(hl)
    cp $53
    jr z,mfs_found
    ld de,12
    add hl,de
    djnz find_mfs
    scf
    ret
mfs_found:
    ld de,4
    or a
    sbc hl,de
    ret
mbr_found:
    ld a,($4738)
    and $80
    cp (hl)
    jp nz,error_selection
    ; A second active partition is never silently deactivated.
    call flush_supported
    jp nz,error_selection
    ld a,($4704)
    cp $59
    jp nz,preflight_only
    ld (armed),a
    ld hl,(new_ptr)
    ld a,(hl)
    xor $80
    ld (hl),a
    ; Same sector-selection logic as ordinary root publication.
    ld a,h
    cp $4a
    db $3f
    call write_root
    ld hl,($4739)
    ld a,(hl)
    xor $80
    ld (hl),a
    ld hl,0
    ld de,0
    ld bc,$8800
    call write_verified
    ld a,$a5
    jp finish

; Main C dialog A: reuses original page/slot selector and snapshot.
menu_command:
    cp 97
    jp nz,$aded
    ld a,4
    jp $a958
menu_type:
    ld a,($aa3d)
    cp 4
    jr z,menu_toggle
    ld a,(hl)
    cp 1
    jp z,$a993
    cp 3
    jp z,$a993
    jp $8c20
menu_toggle:
    ld a,(hl)
    cp 3
    jp z,$a993
    cp $83
    jp z,$a993
    jp $8c20
confirm_text:
    ld a,($aa3d)
    cp 4
    jp nz,confirm_type
    ld hl,toggle_text
    ret
toggle_text:
    db 13,65,99,116,105,118,101,47,73,110,97,99,116,105,118,101,13,89,32,89,101,115,32,81,32,78,111,0


; HDD Boot: use the same strict scanner and root validator as the manager.
; A separate menu entry loads the established KAY runtime at #5E00 before this.
boot_start:
    di
    ld sp,$bff0
    ld hl,$a000
    ld de,$4000
    ld bc,creator_bytes
    ldir
    ld a,5
    ld ($4716),a
    jp $4000

boot_select:
    call mbr_flag_ptr
    jp c,boot_failure
    ld a,(hl)
    cp $80
    jp nz,boot_failure
    ld hl,$4800
    ld de,16
    ld b,63
    ld c,0
    ; Keep pointer to the unique active root entry.
boot_scan:
    ld a,(hl)
    cp $83
    jr nz,boot_next
    inc c
    ld ($4739),hl
boot_next:
    add hl,de
    djnz boot_scan
    ld a,c
    cp 1
    jp nz,boot_failure
    call prepare_geometry
    ld hl,($4739)
    inc hl
    call load_descriptor_span
    ; Divide 32-bit LBA by sectors/cylinder, 16-bit quotient.
    ld hl,(span_start+2)
    ld bc,(geo_bpc)
    or a
    sbc hl,bc
    jp nc,boot_failure
    ld de,(span_start+2)
    ld hl,(span_start)
    ld a,16
boot_divide:
    add hl,hl
    ex de,hl
    adc hl,hl
    or a
    sbc hl,bc
    jr c,boot_restore
    inc de
    jr boot_div_next
boot_restore:
    add hl,bc
boot_div_next:
    ex de,hl
    dec a
    jr nz,boot_divide
    ; Unaligned active partition cannot be represented by existing KAY ABI.
    ld a,d
    or e
    jp nz,boot_failure
    ld ($5e0e),hl
    ld hl,(span_start)
    ld de,(span_start+2)
    ld bc,$6000
    call checked_read
    jp c,boot_failure
    ld hl,($607d)
    ld de,$414b
    or a
    sbc hl,de
    jp nz,boot_failure
    ld a,($607f)
    cp $59
    jp nz,boot_failure
    ld a,($6061)
    ld hl,(geo_heads)
    cp l
    jp nz,boot_failure
    ld a,($6062)
    ld hl,(geo_spt)
    cp l
    jp nz,boot_failure
    ld hl,(geo_bpc)
    add hl,hl
    ld de,($6073)
    or a
    sbc hl,de
    jp nz,boot_failure
    ; KAY stage2 extent: logical blocks, inside selected partition.
    ld hl,(span_len+2)
    ld a,h
    or l
    jp nz,boot_failure
    ld hl,(span_len)
    add hl,hl
    jp c,boot_failure
    ex de,hl
    ld hl,($6091)
    ld a,h
    or l
    jp z,boot_failure
    ld a,($608f)
    or a
    jp z,boot_failure
    ld c,a
    ld b,0
    inc bc
    add hl,bc
    jp c,boot_failure
    or a
    sbc hl,de
    jr c,boot_extent_ok
    jp nz,boot_failure
boot_extent_ok:
    ; Existing stage2 must reside wholly in fixed RAM #6100..#7FFF.
    ld hl,($608c)
    ld a,h
    cp $61
    jp c,boot_failure
    ld a,b
    or a
    jp nz,boot_failure
    ld b,c
    ld c,0
    add hl,bc
    jp c,boot_failure
    ld de,$8000
    or a
    sbc hl,de
    jr c,boot_go
    jp nz,boot_failure
boot_go:
    ; Header already read into #6000. Do not reread it. Legacy loader
    ; checks KAY again and loads stage2 through the original CHS path.
    ld sp,$5dc0
    call $5f7a
    jp boot_failure
boot_fail:
    ; No MFS: retain legacy KAY compatibility only after a successful
    ; MBR read. Any recognizable MFS, malformed root or ATA error: refuse.
    ld a,($4700)
    cp $e2
    jr nz,boot_failure
    call mbr_flag_ptr
    jr nc,boot_failure
    jp $5e00
boot_failure:
    ld sp,$bff0
    call $8f29
    ld hl,boot_error_text
    call $8f58
boot_wait:
    call $a9dc
    ld bc,$7ffd
    ld a,7
    out (c),a
    jp 0
boot_error_text:
    db 72,68,68,32,66,79,79,84,13,78,111,32,118,97,108,105,100,32,97,99,116,105,118,101,13,105,83,45,68,79,83,32,115,121,115,116,101,109,13,65,110,121,32,107,101,121,0
