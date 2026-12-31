; Lab51. #4702 type, #4704 confirm, #4705 gap mode, #4718 expected range or descriptor.
org $4000
    di
    ld sp,$5800
    xor a
    ld ($4700),a
    ld ($4701),a
    ld ($8200),a
    ld ($820e),a
    ld (armed),a
    ld (root_mode),a
    ld hl,$4708
    ld de,$4709
    ld bc,7
    ld (hl),a
    ldir
    ld a,($4716)
    cp 3
    jp nc,scan_root
    ; Validate name, never allow leading spaces or embedded spaces.
    ld hl,$4710
    ld a,(hl)
    cp 32
    jp z,error_selection
    ld b,6
name_loop:
    ld a,(hl)
    cp 32
    jr z,name_padding
    cp 48
    jp c,error_selection
    cp 58
    jr c,name_next
    cp 97
    jp c,error_selection
    cp 123
    jp nc,error_selection
name_next:
    inc hl
    djnz name_loop
    jr name_done
name_padding:
    ld a,(hl)
    cp 32
    jp nz,error_selection
    inc hl
    djnz name_padding
name_done:
    ld a,($4705)
    or a
    jr z,normal_type
    cp 4
    jp nc,error_selection
    ld a,($4716)
    or a
    jp nz,error_selection
    ld a,($4705)
    cp 1
    jr nz,normal_type
    ld a,($4702)
    cp 3
    jp nz,error_selection
normal_type:
    ld a,($4702)
    cp 1
    jr z,calc_collection
    cp 3
    jp nz,error_selection
    ld hl,($4706)
    ld a,h
    or a
    jp z,error_selection
    cp 64
    jp nc,error_selection
    cp 63
    jr nz,isdos_size_ok
    ld a,l
    cp 255
    jp z,error_selection
isdos_size_ok:
    add hl,hl
    ld de,0
    jr length_ready
calc_collection:
    ld a,($4703)
    or a
    jp z,error_selection
    cp 64
    jp nc,error_selection
    ld hl,2
    ld de,0
    ld bc,1281
calc_loop:
    add hl,bc
    jr nc,calc_no_carry
    inc de
calc_no_carry:
    dec a
    jr nz,calc_loop
length_ready:
    ld (request_len),hl
    ld (request_len+2),de
scan_root:
    call scan_mbr
    jp c,finish
    ld a,($4716)
    or a
    jr nz,geometry_done
    ld a,($4702)
    cp 3
    call z,prepare_geometry
geometry_done:
    ld hl,span_start
    ld de,root_lba
    ld bc,4
    ldir
    call index_limits
    jp c,error_bounds
    ld bc,$4800
    call read_pair
    jp c,error_ata
    ld hl,($4bfe)
    ld de,$aa54
    or a
    sbc hl,de
    jr z,root_ready
    ld a,($4716)
    cp 3
    jp z,error_collection
    ; A completely zero root is the original ProfROM state after MBR creation.
    ld hl,$4800
    ld bc,1024
    call zero_bytes
    jp nz,error_collection
    ; Use the observed original PAD policy: reserve from root+2 to LBA1024.
    ld hl,(root_lba+2)
    ld a,h
    or l
    ld hl,(root_lba)
    or h
    jp nz,error_bounds
    ld a,l
    cp 32
    jr z,fresh_supported
    cp 63
    jp nz,error_bounds
fresh_supported:
    inc hl
    inc hl
    ld ($4801),hl
    ex de,hl
    ld hl,1024
    or a
    sbc hl,de
    ld ($4806),hl
    ld a,4
    ld ($4800),a
    ld hl,pad_name
    ld de,$480a
    ld bc,6
    ldir
    ld hl,$aa54
    ld ($4bfe),hl
    ld a,1
    ld (root_mode),a
root_ready:
    ; Root table: contiguous active descriptors then completely empty slots.
    ; Validate the entire root before publishing any change.
    ld hl,$4800
    ld (scan_ptr),hl
    xor a
    ld (empty_seen),a
    ld a,63
    ld (remaining),a
root_loop:
    ld hl,(scan_ptr)
    ld a,(hl)
    or a
    jr z,root_empty
    ld a,(empty_seen)
    or a
    jp nz,error_bounds
    ld a,(hl)
    call root_type_allowed
    jp nz,error_bounds
    inc hl
    call load_descriptor_span
    call verify_span
    jp c,error_bounds
    ld hl,(scan_ptr)
    ld a,(hl)
    call check_root_service
    jp c,error_bounds
    ld a,($4716)
    or a
    call z,helper_base
    call advance_range
    ld a,($4716)
    cp 2
    jr nc,root_next
    ld hl,(scan_ptr)
    ld de,10
    add hl,de
    ld de,$4710
    ld bc,6
    call compare_bytes
    jp z,error_selection
    jr root_next
root_empty:
    ld bc,16
    call zero_bytes
    jp nz,error_bounds
    ld a,(empty_seen)
    or a
    jr nz,root_next
    inc a
    ld (empty_seen),a
    ld hl,(scan_ptr)
    ld (new_ptr),hl
root_next:
    call next_descriptor
    ld hl,remaining
    dec (hl)
    jr nz,root_loop
    ld a,($4716)
    cp 3
    jp z,recalc_children
    cp 5
    jp z,active_base+15
    or a
    jp nz,manage
    ld a,(empty_seen)
    or a
    jp z,error_full
    ld a,($4705)
    or a
    jr z,append_region
    cp 2
    jp z,list_done
    ld hl,(gap_ptr)
    ld a,h
    or l
    jp z,error_bounds
    ; Crossing the sector boundary: require durable ordered writes for G/H.
    ld de,(new_ptr)
    ld a,h
    xor d
    and 2
    ld (root_mode),a
    jr z,use_gap
    call flush_supported
    jp nz,error_selection
    jr use_gap
append_region:
    ; Same reserved region floor as G/H; never allocate below LBA1024.
    ld hl,(range_lo)
    ld de,(range_lo+2)
    ld a,d
    or e
    jr nz,append_start_ok
    ld a,h
    cp 4
    jp c,error_bounds
append_start_ok:
    call align_start
    jp c,error_bounds
    ld (span_start),hl
    ld (span_start+2),de
    ld hl,(request_len)
    ld de,(request_len+2)
    ld (span_len),hl
    ld (span_len+2),de
    call verify_span
    jp c,error_bounds
    ld hl,span_start
    ld de,new_start
    ld bc,4
    ldir
    ld hl,span_end
    ld c,4
    ldir
use_gap:
    ; new_start/end were saved by find_gap; explicit metadata-only allocation.
    ld hl,new_start
    ld de,$4708
    ld bc,8
    ldir
validate_preview:
    ld a,($4704)
    cp $59
    jp nz,preflight_only
    ; Require unchanged preview range (not silently choose a different hole).
    ld hl,new_start
    ld de,$4718
    ld bc,8
    call compare_bytes
    jp nz,error_selection
    ld a,($4705)
    or a
    jr z,prepare_record
    ; Shift [insertion,empty) up one slot, including across root sectors.
    ld hl,(new_ptr)
    ld de,(gap_ptr)
    or a
    sbc hl,de
    ld b,h
    ld c,l
    ld hl,(new_ptr)
    dec hl
    push hl
    ld de,16
    add hl,de
    ex de,hl
    pop hl
    db 237,184 ; LDDR
    ld hl,(gap_ptr)
    ld (new_ptr),hl
prepare_record:
    ld hl,new_start
    ld de,iter_lba
    ld bc,4
    ldir
    ld a,$59
commit_record:
    ld (armed),a
    ; Build root entry in memory only, retaining the rest of the table.
    ld a,($4702)
    ld (record),a
    ld hl,new_start
    ld de,record+1
    ld bc,4
    ldir
    inc de
    ld hl,request_len
    ld c,4
    ldir
    ld hl,$4710
    ld c,6
    ldir
    ld hl,record
    ld de,(new_ptr)
    ld c,16
    ldir
    ld a,($4702)
    cp 3
    jp z,check_isdos
    ; Canonical new collection: clean unused records, no copied scratch entries.
    ld hl,$4c00
    ld de,$4c01
    ld bc,1023
    ld (hl),0
    ldir
    ld hl,$5254
    ld ($4ffc),hl
    ld hl,$aa54
    ld ($4ffe),hl
    ld hl,$4c00
    ld (child_ptr),hl
    ld hl,(new_start)
    ld de,(new_start+2)
    ld bc,2
    add hl,bc
    jr nc,child_first_ok
    inc de
child_first_ok:
    ld (child_lba),hl
    ld (child_lba+2),de
    ld hl,1281
    ld (record+6),hl
    ld hl,0
    ld (record+8),hl
    ld hl,disk_prefix
    ld de,record+10
    ld bc,6
    ldir
    ld a,($4703)
    ld (remaining),a
child_loop:
    ld hl,child_lba
    ld de,record+1
    ld bc,4
    ldir
    ld hl,record
    ld de,(child_ptr)
    ld c,16
    ldir
    ld (child_ptr),de
    ld hl,(child_lba)
    ld de,(child_lba+2)
    ld bc,1281
    add hl,bc
    jr nc,child_next_ok
    inc de
child_next_ok:
    ld (child_lba),hl
    ld (child_lba+2),de
    ld hl,record+15
    inc (hl)
    ld a,(hl)
    cp 58
    jr nz,child_digit_ok
    ld (hl),48
    dec hl
    inc (hl)
child_digit_ok:
    ld hl,remaining
    dec (hl)
    jr nz,child_loop
    ; Verify calculated child end against independently validated new end.
    ld hl,child_lba
    ld de,new_end
    ld bc,4
    call compare_bytes
    jp nz,error_bounds
    jr zero_scan
check_isdos:
    ld a,($4705)
    or a
    jp nz,publish_root
zero_scan:
    ld hl,(iter_lba)
    ld de,(iter_lba+2)
    ld bc,$5000
    call checked_read
    jp c,error_ata
    ld hl,$5000
    ld bc,512
    call zero_bytes
    jr nz,check_resume
    jr checked_sector
check_resume:
    call helper_base+6
checked_sector:
    ld hl,(iter_lba)
    ld de,(iter_lba+2)
    inc hl
    ld a,h
    or l
    jr nz,zero_inc_ok
    inc de
zero_inc_ok:
    ld (iter_lba),hl
    ld (iter_lba+2),de
    ld bc,(new_end)
    or a
    sbc hl,bc
    jr nz,zero_scan
    ld hl,(new_end+2)
    or a
    sbc hl,de
    jr nz,zero_scan
    ld a,($4702)
    cp 3
    jp z,publish_root
    ; Only exact child metadata may be replayed after an interrupted write.
    ld hl,(new_start)
    ld de,(new_start+2)
    ld bc,$4c00
    call write_verified
    ld hl,(new_start)
    ld de,(new_start+2)
    inc hl
    ld a,h
    or l
    jr nz,child_second_ok
    inc de
child_second_ok:
    ld bc,$4e00
    call write_verified
    jp publish_root
manage:
    ; Only already initialized root; never touch PAD or active SYSTEM.
    ld a,(root_mode)
    or a
    jp nz,error_selection
    ld a,($4717)
    cp 63
    jp nc,error_selection
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld de,$4800
    add hl,de
    ld (new_ptr),hl
    ld a,($4716)
    cp 4
    jp z,active_base
    cp 6
    jp z,active_base+24
    ld a,(hl)
    cp 1
    jr z,manage_type_ok
    cp 3
    jp nz,error_selection
manage_type_ok:
    push hl
    ld de,$4718
    ld bc,16
    call compare_bytes
    jp nz,error_selection
    pop hl
    ld a,($4716)
    cp 1
    jr z,manage_validate
    cp 2
    jp nz,error_selection
    ; Check capability before preview or confirmation of a crossing delete.
    ld a,h
    cp $4a
    jr nc,manage_validate
    ld a,($4a00)
    or a
    jr z,manage_validate
    call flush_supported
    jp nz,error_selection
    ld a,2
    ld (root_mode),a
manage_validate:
    ld a,($4704)
    cp $59
    jp nz,preflight_only
    ld (armed),a
    ld hl,(new_ptr)
    ld a,($4716)
    cp 2
    jr z,manage_remove
    ld de,10
    add hl,de
    ex de,hl
    ld hl,$4710
    ld bc,6
    ldir
    jr publish_root
manage_remove:
    ; Crossing mode already established before confirmation.
compact_shift:
    ex de,hl
    ld hl,$4be0
    or a
    sbc hl,de
    jr z,compact_clear
    ; BC = last descriptor address minus selected address; DE stays selected.
    ld b,h
    ld c,l
    ld hl,16
    add hl,de
    ldir
compact_clear:
    ld hl,$4be0
    ld b,16
compact_zero:
    ld (hl),0
    inc hl
    djnz compact_zero
publish_root:
    ; First phase never loses a surviving descriptor: insertion writes the
    ; second sector first, deletion the first. A complete first write leaves
    ; an exact duplicate at slots 31/32 for shifts. Strict validation rejects it.
    ; New-root initialization also writes the marker sector first.
    ; Recovery requires an offline pre-operation HDI, never blind repair.
    ld a,(root_mode)
    or a
    jr z,normal_publish
    ld a,($4716)
    cp 2
    jr z,delete_cross
    scf
    call write_root
    or a
    jr publish_final
delete_cross:
    or a
    call write_root
    scf
    jr publish_final
normal_publish:
    ld a,(new_ptr+1)
    cp $4a
    db $3f ; CCF
publish_final:
    call write_root
    ld a,$a5
    jr finish
write_root:
    ld hl,(root_lba)
    ld de,(root_lba+2)
    ld bc,$4800
    jr nc,write_root_sector
    inc hl
    ld a,h
    or l
    jr nz,root_second_ok
    inc de
root_second_ok:
    ld b,$4a
write_root_sector:
    jp write_verified
preflight_only:
    ld a,$a6
    jr finish
error_ata:
    ld a,$e1
    jr finish
error_mbr:
    ld a,$e2
    jr finish
error_bounds:
    ld a,$e4
    jr finish
error_collection:
    ld a,$e5
    jr finish
error_write:
    ld a,$e8
    jr finish
error_verify:
    ld a,$e9
    jr finish
error_selection:
    ld a,$ea
    jr finish
error_nonzero:
    ld a,$ec
    jr finish
error_full:
    ld a,$ed
finish:
    ld ($4700),a
    ld a,($4716)
    cp 5
    jp z,active_base+18
    xor a
    ld (armed),a
    ld sp,$5800
    di
halt_loop:
    jp $a800

; Only explicit metadata callsites reach ATA write; complete readback verification.
; BC source, DE:HL LBA. No calls to BIOS. Does not publish parent on child failure.
write_verified:
    ld a,(armed)
    cp $59
    jr nz,error_write
    call ata_write
    jr c,error_write
    push bc
    ld bc,$5200
    call checked_read
    jr c,error_verify
    pop hl
    ld de,$5200
    ld bc,512
    call compare_bytes
    jr nz,error_verify
    ld hl,$4701
    inc (hl)
    call flush_if_supported
    jp c,error_write
    ret

root_lba:
    dw 0
    dw 0
new_start:
    dw 0
    dw 0
new_end:
    dw 0
    dw 0
request_len:
    dw 0
    dw 0
iter_lba:
    dw 0
    dw 0
child_lba:
    dw 0
    dw 0
new_ptr:
    dw 0
child_ptr:
    dw 0
empty_seen:
    db 0
armed:
    db 0
record:
    defs 16
disk_prefix:
    db 68,105,115,107,48,49

; 0: one sector, 1: fresh root (legacy), 2: crossing shift with barriers.
root_mode:
    db 0
pad_name:
    db 112,97,100,32,32,32
gap_ptr:
    dw 0
list_done:
    ; First-sector gaps are offered only when the requested cross-shift is safe.
    call flush_supported
    jp z,preflight_only
list_filter:
    call helper_base+3
    jp preflight_only
 ; Recalc only: complete root validation succeeded. Reuse #4C00 child
; buffer and common 32-bit bounds routines. No writes or selection changes.
; Root is immutable in #4800; do not reuse Copy's selection/snapshot logic.
recalc_children:
    ld hl,$4800
recalc_root_next:
    ld a,(hl)
    or a
    jp z,active_base+21
    cp 1
    jr nz,recalc_skip
    push hl
    inc hl
    call load_descriptor_span
    ; The complete root was validated before entering this pass and the
    ; child buffer does not overlap it. Recompute its exclusive end only.
    ; No repeat of capacity, ordering, nonzero-length or overflow checks.
    ld hl,(span_start)
    ld de,(span_len)
    add hl,de
    ld (span_end),hl
    ld hl,(span_start+2)
    ld de,(span_len+2)
    adc hl,de
    ld (span_end+2),hl
    call index_limits
    jr c,recalc_bad
    ld bc,$4c00
    call read_pair
    jr c,recalc_ata_bad
    ld hl,($4ffc)
    ld de,$5254
    or a
    sbc hl,de
    jr nz,recalc_sig_bad
    ld hl,($4ffe)
    ld de,$aa54
    or a
    sbc hl,de
    jr nz,recalc_sig_bad
    ld hl,$4c00
    ld (scan_ptr),hl
    ld a,63
    ld (remaining),a
recalc_child_next:
    ld hl,(scan_ptr)
    ld a,(hl)
    or a
    jr z,recalc_child_skip
    cp 1
    jr nz,recalc_bad
    inc hl
    call load_descriptor_span
    call verify_span
    jr c,recalc_bad
    ld hl,(span_len+2)
    ld a,h
    or l
    jr nz,recalc_bad
    ld hl,(span_len)
    ld de,1281
    or a
    sbc hl,de
    jr nz,recalc_bad
    call advance_range
recalc_child_skip:
    call next_descriptor
    ld hl,remaining
    dec (hl)
    jr nz,recalc_child_next
    pop hl
recalc_skip:
    ld de,16
    add hl,de
    ld a,h
    cp $4b
    jp nz,recalc_root_next
    ld a,l
    cp $f0
    jp nz,recalc_root_next
    jp active_base+21
recalc_bad:
    pop hl
    jp error_bounds
recalc_ata_bad:
    pop hl
    jp error_ata
recalc_sig_bad:
    pop hl
    jp error_collection

; Existing ide+6 uses 16-bit starting cylinder and 256-byte blocks.
; Only new type 03 allocations need geometry. Do not change existing descriptors.
prepare_geometry:
    ld hl,(geo_heads)
    ld a,h
    or a
    jp nz,error_selection
    ld a,l
    or a
    jp z,error_selection
    cp 17
    jp nc,error_selection
    ld b,a
    ld de,(geo_spt)
    ld a,d
    or a
    jp nz,error_selection
    ld a,e
    or a
    jp z,error_selection
    cp 64
    jp nc,error_selection
    ld hl,0
geometry_multiply:
    add hl,de
    djnz geometry_multiply
    ld (geo_bpc),hl
    ret

; DE:HL start → next cylinder boundary (unchanged if already aligned).
; CY=1 for a start outside the driver's 16-bit cylinder range.
; Bounded 32-bit division in alternate registers; no memory scans.
align_start:
    ld a,($4702)
    cp 3
    jr z,align_isdos
    or a
    ret
align_isdos:
    push de
    push hl
    exx
    ld hl,0
    ld de,(geo_bpc)
    ld b,32
align_bit:
    exx
    add hl,hl
    rl e
    rl d
    exx
    adc hl,hl
    or a
    sbc hl,de
    jr nc,align_next
    add hl,de
align_next:
    djnz align_bit
    ld a,h
    or l
    jr z,align_delta
    ex de,hl
    or a
    sbc hl,de
align_delta:
    push hl
    exx
    pop bc
    pop hl
    pop de
    add hl,bc
    jr nc,align_range
    inc de
align_range:
    push hl
    push de
    ex de,hl
    ld bc,(geo_bpc)
    or a
    sbc hl,bc
    pop de
    pop hl
    ; SBC carry means high word < sectors/cylinder, hence cylinder <=65535.
    db $3f
    ret

local_end:
