; Copy selection on virtual disk list. Root selection snapshot stored before read.
copy_select:
    ld a,(page)
    add a,a
    add a,a
    add a,e
    cp 63
    jp nc,keywait
    ld (copy_disk),a
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld de,$8800
    add hl,de
    ld a,(hl)
    cp 1
    jp nz,keywait
    ld de,copy_disk_snapshot
    ld bc,16
    ldir
    ; A laboratory ROM2 marker couples the exact ROM1 driver to UI.
    ld bc,$7ffd
    ld a,6
    out (c),a
    ld hl,$212b
    ld de,copy_marker
    ld b,8
copy_rom_check:
    ld a,(de)
    cp (hl)
    jr nz,copy_rom_fail
    inc hl
    inc de
    djnz copy_rom_check
    ld bc,$7ffd
    ld a,$16
    out (c),a
    call clear
    ld hl,copy_title
    call puts
    ld hl,copy_root_snapshot+10
    call copy_name
    ld a,47
    call glyph
    ld hl,copy_disk_snapshot+10
    call copy_name
    ld hl,copy_options
    call puts
copy_direction:
    call create_key
    cp 113
    jp z,$8c20
    cp 102
    jr z,copy_import
    cp 98
    jr nz,copy_direction
    ld a,1
    jr copy_direction_set
copy_import:
    xor a
copy_direction_set:
    ld (copy_mode),a
    xor a
    ld (copy_confirmed),a
    jp copy_invoke
copy_rom_fail:
    ld bc,$7ffd
    ld a,$16
    out (c),a
    call clear
    ld hl,copy_no_rom
    call puts
    jp copy_wait
copy_name:
    ld b,6
copy_name_loop:
    ld a,(hl)
    call glyph
    inc hl
    djnz copy_name_loop
    ret
copy_invoke:
    ; Fletcher-style checksum of immutable loaded module before copying.
    ld a,(copy_mode)
    or a
    jr nz,copy_module_writer
    ld de,$b000
    ld bc,reader_len
    ld hl,reader_sum
    jr copy_module_check
copy_module_writer:
    ld de,$b680
    ld bc,writer_len
    ld hl,writer_sum
copy_module_check:
    ld (copy_expected),hl
    push de
    push bc
    ld hl,0
copy_sum_loop:
    ld a,(de)
    add a,l
    ld l,a
    ld a,h
    add a,l
    ld h,a
    inc de
    dec bc
    ld a,b
    or c
    jr nz,copy_sum_loop
    pop bc
    pop de
    ; Compare HL with saved checksum without corrupting BC or source DE.
    push de
    ld de,(copy_expected)
    or a
    sbc hl,de
    pop de
    jr nz,copy_bad_checksum
    ex de,hl
    ld de,$4000
    ldir
    ld a,(copy_collection)
    ld ($4702),a
    ld a,(copy_disk)
    ld ($4703),a
    ld a,(copy_confirmed)
    ld ($4704),a
    ld hl,copy_root_snapshot
    ld de,$4720
    ld bc,32
    ldir
    ld bc,$7ffd
    ld a,$10
    out (c),a
    jp $4000
copy_bad_checksum:
    call clear
    ld hl,copy_bad_module
    call puts
    jp copy_wait
copy_return:
    ld sp,$b000
    ld bc,$7ffd
    ld a,$16
    out (c),a
    ld a,($4700)
    ld (copy_status),a
    ld a,($4701)
    ld (copy_tracks),a
    ld hl,($4706)
    ld (copy_verified),hl
    call clear
    ld a,(copy_status)
    cp $a6
    jr nz,copy_result
    ld a,(copy_mode)
    or a
    ld hl,copy_from
    jr z,copy_confirm_text
    ld hl,copy_to
copy_confirm_text:
    call puts
    ld hl,copy_overwrite
    call puts
copy_confirm_poll:
    call create_key
    cp 113
    jp z,$8c20
    cp 121
    jr nz,copy_confirm_poll
    ld a,$59
    ld (copy_confirmed),a
    jp copy_invoke
copy_result:
    ld hl,copy_status_text
    call puts
    ld a,(copy_status)
    call hex8
    ld hl,copy_tracks_text
    call puts
    ld a,(copy_tracks)
    call hex8
    ld hl,copy_end_text
    call puts
copy_wait:
    call create_key
    jp $8c20
copy_marker:
    db 77,70,83,52,54,86,71,57
copy_collection:
    db 0
copy_disk:
    db 0
copy_root_snapshot:
    defs 16
copy_disk_snapshot:
    defs 16
copy_mode:
    db 0
copy_confirmed:
    db 0
copy_status:
    db 0
copy_tracks:
    db 0
copy_verified:
    dw 0
copy_expected:
    dw 0
