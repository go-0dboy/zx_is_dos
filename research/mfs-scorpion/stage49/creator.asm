; Lab16 append-only creator on initialized MFS. RAM-only standalone.
; 9002=type 1 collection or 3 iS-DOS; 9003=count disks; 9004=59 confirm;
; 9006=size in KiB for 03; 9010..9015 name lower-case/digits, space padded.
; Output 9000 status, 9001 verified metadata writes, 9008..900f [new start,end).
org $4000
    di
    ld sp,$5800
    xor a
    ld ($4700),a
    ld ($4701),a
    ld (armed),a
    ld (fresh),a
    ld hl,0
    ld ($4708),hl
    ld ($470a),hl
    ld ($470c),hl
    ld ($470e),hl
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
    cp 1
    jp nz,error_selection
    ld a,($4716)
    or a
    jp nz,error_selection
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
    cp 128
    jp nc,error_selection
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
    ld de,0
    ld hl,0
    ld bc,$4800
    call ata_identify
    jp c,error_ata
    ld a,($4863)
    bit 1,a
    jp z,error_ata
    ld hl,($4878)
    ld de,($487a)
    ld (capacity),hl
    ld (capacity+2),de
    ; Conservative LBA28 profile, reject capacity outside the 28-bit address space.
    ld a,d
    cp $10
    jp nc,error_bounds
    or e
    or h
    or l
    jp z,error_bounds
    ld de,0
    ld hl,0
    ld bc,$4800
    call checked_read
    jp c,error_ata
    ld hl,($49fe)
    ld de,$aa55
    or a
    sbc hl,de
    jp nz,error_mbr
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
    ld hl,$49be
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
    jp nz,error_mbr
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
    jp nz,error_mbr
mbr_type_ok:
    ld de,4
    add hl,de
    call load_span
    call verify_span
    jp c,error_bounds
    call advance_range
    ld a,(entry_type)
    cp $53
    jr nz,mbr_next
    ld a,(found)
    or a
    jp nz,error_mbr
    call save_chosen
mbr_next:
    ld hl,(scan_ptr)
    ld de,16
    add hl,de
    ld (scan_ptr),hl
    ld a,(remaining)
    dec a
    ld (remaining),a
    jr nz,mbr_loop
    ld a,(found)
    or a
    jp z,error_mbr
    call restore_chosen
    ld hl,(span_start)
    ld (root_lba),hl
    ld hl,(span_start+2)
    ld (root_lba+2),hl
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
    ; A completely zero root is the original ProfROM state after MBR creation.
    ld hl,$4800
    ld bc,1024
fresh_check:
    ld a,(hl)
    or a
    jp nz,error_collection
    inc hl
    dec bc
    ld a,b
    or c
    jr nz,fresh_check
    ; Use the observed original PAD policy: reserve from root+2 to LBA1024.
    ld hl,(root_lba+2)
    ld a,h
    or l
    jp nz,error_bounds
    ld hl,(root_lba)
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
    ld (fresh),a
root_ready:
    ; Root table: contiguous active descriptors then completely empty slots.
    ; Existing root names, spans and types preserved. Never fill gaps.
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
    cp 1
    jr z,root_type_ok
    cp 3
    jr z,root_type_ok
    cp $83
    jr z,root_type_ok
    cp 4
    jp nz,error_bounds
root_type_ok:
    inc hl
    call load_descriptor_span
    call verify_span
    jp c,error_bounds
    call find_gap
    call advance_range
    ld a,($4716)
    cp 2
    jr z,root_next
    ld hl,(scan_ptr)
    ld de,10
    add hl,de
    ld de,$4710
    ld b,6
duplicate_loop:
    ld a,(de)
    cp (hl)
    jr nz,root_next
    inc hl
    inc de
    djnz duplicate_loop
    jp error_selection
root_empty:
    ld b,16
empty_loop:
    ld a,(hl)
    or a
    jp nz,error_bounds
    inc hl
    djnz empty_loop
    ld a,(empty_seen)
    or a
    jr nz,root_next
    inc a
    ld (empty_seen),a
    ld hl,(scan_ptr)
    ld (new_ptr),hl
root_next:
    ld hl,(scan_ptr)
    ld de,16
    add hl,de
    ld (scan_ptr),hl
    ld a,(remaining)
    dec a
    ld (remaining),a
    jp nz,root_loop
    ld a,($4716)
    or a
    jp nz,manage
    ld a,(empty_seen)
    or a
    jp z,error_full
    ld a,($4705)
    or a
    jr z,append_region
    ld hl,(gap_ptr)
    ld a,h
    or l
    jp z,error_bounds
    ; Single-sector insertion only: avoid a new two-sector partial-update case.
    ld de,(new_ptr)
    ld a,h
    xor d
    bit 1,a
    jp nz,error_selection
    jp use_gap
append_region:
    ; New region must be beyond reserved service LBA58; never use earlier gap.
    ld hl,(range_lo)
    ld de,(range_lo+2)
    ld a,d
    or e
    jr nz,append_start_ok
    ld bc,59
    or a
    sbc hl,bc
    jp c,error_bounds
    ld hl,(range_lo)
append_start_ok:
    ld (span_start),hl
    ld (span_start+2),de
    ld hl,(request_len)
    ld de,(request_len+2)
    ld (span_len),hl
    ld (span_len+2),de
    call verify_span
    jp c,error_bounds
    ld hl,(span_start)
    ld de,(span_start+2)
    ld (new_start),hl
    ld (new_start+2),de
    ld ($4708),hl
    ld ($470a),de
    ld (iter_lba),hl
    ld (iter_lba+2),de
    ld hl,(span_end)
    ld de,(span_end+2)
    ld (new_end),hl
    ld (new_end+2),de
    ld ($470c),hl
    ld ($470e),de
    jp zero_scan
use_gap:
    ; new_start/end were saved by find_gap; explicit metadata-only allocation.
    ld hl,new_start
    ld de,$4708
    ld bc,8
    ldir
    ld a,($4704)
    cp $59
    jp nz,preflight_only
    ; Require unchanged preview range (not silently choose a different hole).
    ld hl,new_start
    ld de,$4718
    ld b,8
gap_match:
    ld a,(de)
    cp (hl)
    jp nz,error_selection
    inc hl
    inc de
    djnz gap_match
    ; Shift [insertion,empty) up one slot; empty slot and insert same sector.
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
    ld a,$59
    jp commit_record
    ; Conservative: ALL candidate data must be zero before publishing any entry.
    ; No implicit formatting, no overwriting residual unallocated bytes.
zero_scan:
    ld hl,(iter_lba)
    ld de,(iter_lba+2)
    ld bc,$5000
    call checked_read
    jp c,error_ata
    ld hl,$5000
    ld bc,512
zero_loop:
    ld a,(hl)
    or a
    jp nz,error_nonzero
    inc hl
    dec bc
    ld a,b
    or c
    jr nz,zero_loop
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
    ld a,($4704)
    cp $59
    jp nz,preflight_only
commit_record:
    ld (armed),a
    ; Build root entry in memory only, retaining the rest of the table.
    ld a,($4702)
    ld (record),a
    ld hl,(new_start)
    ld (record+1),hl
    ld hl,(new_start+2)
    ld (record+3),hl
    ld hl,(request_len)
    ld (record+6),hl
    ld hl,(request_len+2)
    ld (record+8),hl
    ld hl,$4710
    ld de,record+10
    ld bc,6
    ldir
    ld hl,record
    ld de,(new_ptr)
    ld bc,16
    ldir
    ld a,($4702)
    cp 3
    jp z,publish_root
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
    ld hl,(child_lba)
    ld de,(child_lba+2)
    ld (record+1),hl
    ld (record+3),de
    ld hl,record
    ld de,(child_ptr)
    ld bc,16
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
    ld a,(remaining)
    dec a
    ld (remaining),a
    jr nz,child_loop
    ; Verify calculated child end against independently validated new end.
    ld hl,(child_lba)
    ld de,(new_end)
    or a
    sbc hl,de
    jp nz,error_bounds
    ld hl,(child_lba+2)
    ld de,(new_end+2)
    or a
    sbc hl,de
    jp nz,error_bounds
    ; Child table published first; headers already verified all-zero.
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
    ld a,(fresh)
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
    ld a,(hl)
    cp 1
    jr z,manage_type_ok
    cp 3
    jp nz,error_selection
manage_type_ok:
    push hl
    ld de,$4718
    ld b,16
manage_match:
    ld a,(de)
    cp (hl)
    jp nz,error_selection
    inc de
    inc hl
    djnz manage_match
    pop hl
    ld a,($4716)
    cp 1
    jr z,manage_validate
    cp 2
    jp nz,error_selection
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
    ; Copy subsequent descriptors left by one, then clear last slot.
    ; Source/dest overlap with source higher: LDIR is safe.
    ; If slot32 was occupied and selected slot<32, both sectors changed.
    xor a
    ld (compact_cross),a
    ld a,h
    cp $4a
    jr nc,compact_shift
    ld a,($4a00)
    or a
    jr z,compact_shift
    inc a
    ld (compact_cross),a
compact_shift:
    ld de,$4be0
    or a
    sbc hl,de
    jr z,compact_clear
    ; BC = last descriptor address minus selected address.
    ex de,hl
    ld hl,0
    or a
    sbc hl,de
    ld b,h
    ld c,l
    ld hl,(new_ptr)
    ex de,hl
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
    ; First sector before second: interruption may duplicate boundary
    ; descriptor, but does not intentionally drop the surviving record.
    ld a,(compact_cross)
    or a
    jr z,publish_root
    ld hl,(root_lba)
    ld de,(root_lba+2)
    ld bc,$4800
    call write_verified
    ld hl,$4a00
    ld (new_ptr),hl
publish_root:
    ; In a new root, publish the marker sector before the descriptor sector.
    ; Interrupted initialization leaves an invalid root and requires inspection.
    ld a,(fresh)
    or a
    jr z,normal_publish
    ld hl,(root_lba)
    inc hl
    ld de,0
    ld bc,$4a00
    call write_verified
normal_publish:
    ; Single changed root sector: each 16-byte entry is entirely inside a sector.
    ld hl,(new_ptr)
    ld a,h
    cp $4a
    ld hl,(root_lba)
    ld de,(root_lba+2)
    ld bc,$4800
    jr c,root_write
    inc hl
    ld a,h
    or l
    jr nz,root_second_ok
    inc de
root_second_ok:
    ld bc,$4a00
root_write:
    call write_verified
    ld a,$a5
    jr finish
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
    jp nz,error_write
    call ata_write
    jp c,error_write
    push bc
    ld bc,$5200
    call checked_read
    jp c,error_verify
    pop hl
    ld de,$5200
    ld bc,512
write_compare:
    ld a,(de)
    cp (hl)
    jp nz,error_verify
    inc hl
    inc de
    dec bc
    ld a,b
    or c
    jr nz,write_compare
    ld a,($4701)
    inc a
    ld ($4701),a
    ret

compact_cross:
    db 0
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
advance_range:
    ld hl,(span_end)
    ld (range_lo),hl
    ld hl,(span_end+2)
    ld (range_lo+2),hl
    ret
save_chosen:
    ld hl,(span_start)
    ld (chosen_start),hl
    ld hl,(span_start+2)
    ld (chosen_start+2),hl
    ld hl,(span_end)
    ld (chosen_end),hl
    ld hl,(span_end+2)
    ld (chosen_end+2),hl
    ld a,1
    ld (found),a
    ret
restore_chosen:
    ld hl,(chosen_start)
    ld (span_start),hl
    ld hl,(chosen_start+2)
    ld (span_start+2),hl
    ld hl,(chosen_end)
    ld (span_end),hl
    ld hl,(chosen_end+2)
    ld (span_end+2),hl
    ret


scan_ptr:
    dw 0
remaining:
    db 0
entry_type:
    db 0
found:
    db 0
table_mode:
    db 0
slot:
    db 0
wanted:
    db 0
chosen_start:
    dw 0
    dw 0
chosen_end:
    dw 0
    dw 0

; Load 4-byte start and 4-byte length from MBR (contiguous).

fresh:
    db 0
pad_name:
    db 112,97,100,32,32,32
gap_ptr:
    dw 0
find_gap:
    ld a,($4705)
    or a
    ret z
    ld hl,(gap_ptr)
    ld a,h
    or l
    ret nz
    ld hl,(range_lo+2)
    ld a,h
    or l
    jr nz,gap_min_ok
    ld a,(range_lo+1)
    cp 4
    ret c
gap_min_ok:
    ld hl,(range_lo)
    ld bc,(request_len)
    add hl,bc
    ld (new_end),hl
    ld hl,(range_lo+2)
    ld bc,(request_len+2)
    adc hl,bc
    ret c
    ld (new_end+2),hl
    ld hl,(span_start)
    ld bc,(new_end)
    or a
    sbc hl,bc
    ld hl,(span_start+2)
    ld bc,(new_end+2)
    sbc hl,bc
    ret c
    ld hl,(range_lo)
    ld (new_start),hl
    ld hl,(range_lo+2)
    ld (new_start+2),hl
    ld hl,(scan_ptr)
    ld (gap_ptr),hl
    ret
local_end:
 pad $9400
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

; NemoIDE single-sector LBA28 read/write driver, derived from Lab04 read-only. DE:HL = LBA, BC = destination (512 bytes).
; Preserves BC/DE/HL. Carry = invalid address, device error or timeout.
; Caller must provide a writable 512-byte buffer, prevent paging/IRQ reentry.
ata_read:
    LD A,$20
    JR ata_command
; IDENTIFY DEVICE, destination BC. DE:HL must be 0.
ata_identify:
    LD A,$EC
    JR ata_command
ata_write:
    LD A,$30
ata_command:
    LD (ata_cmd),A
    PUSH BC
    PUSH DE
    PUSH HL
    LD A,D
    AND $F0
    JP NZ,ata_bad
    LD (ata_dest),BC
    LD A,D
    OR $E0
    LD BC,$80D0
    OUT (C),A
    LD BC,$80F0
    ; 4 status reads after drive selection (minimum settling delay).
    IN A,(C)
    IN A,(C)
    IN A,(C)
    IN A,(C)
    PUSH DE
    LD DE,0
ata_ready:
    IN A,(C)
    CP $FF
    JR Z,ata_not_ready
    BIT 7,A
    JR NZ,ata_wait_ready
    BIT 3,A
    JR NZ,ata_not_ready
    BIT 6,A
    JR NZ,ata_ready_ok
ata_wait_ready:
    DEC DE
    LD A,D
    OR E
    JR NZ,ata_ready
ata_not_ready:
    POP DE
    JR ata_bad
ata_ready_ok:
    POP DE
    LD A,(ata_cmd)
    CP $EC
    JR Z,ata_issue
    LD BC,$8050
    LD A,1
    OUT (C),A
    LD BC,$8070
    LD A,L
    OUT (C),A
    LD BC,$8090
    LD A,H
    OUT (C),A
    LD BC,$80B0
    LD A,E
    OUT (C),A
ata_issue:
    LD BC,$80F0
    LD A,(ata_cmd)
    OUT (C),A
    IN A,(C)
    IN A,(C)
    IN A,(C)
    IN A,(C)
    LD DE,0
ata_poll:
    IN A,(C)
    CP $FF
    JR Z,ata_bad
    BIT 7,A
    JR NZ,ata_wait
    BIT 5,A
    JR NZ,ata_bad
    BIT 0,A
    JR NZ,ata_bad
    BIT 3,A
    JR NZ,ata_transfer
ata_wait:
    DEC DE
    LD A,D
    OR E
    JR NZ,ata_poll
ata_bad:
    SCF
    JR ata_exit
ata_transfer:
    LD A,(ata_cmd)
    CP $30
    JR Z,ata_write_transfer
    LD HL,(ata_dest)
    LD D,0
ata_word:
    LD BC,$8010
    IN A,(C)
    LD (HL),A
    INC HL
    LD BC,$8011
    IN A,(C)
    LD (HL),A
    INC HL
    DEC D
    JR NZ,ata_word
    JR ata_complete_setup
ata_write_transfer:
    LD HL,(ata_dest)
    LD D,0
ata_write_word:
    INC HL
    LD A,(HL)
    LD BC,$8011
    OUT (C),A
    DEC HL
    LD A,(HL)
    LD BC,$8010
    OUT (C),A
    INC HL
    INC HL
    DEC D
    JR NZ,ata_write_word
ata_complete_setup:
    LD BC,$80F0
    LD DE,0
ata_complete:
    IN A,(C)
    CP $FF
    JR Z,ata_bad
    BIT 7,A
    JR NZ,ata_wait_end
    AND $29 ; DF, DRQ, ERR must all be clear
    JR NZ,ata_bad
    OR A
    JR ata_exit
ata_wait_end:
    DEC DE
    LD A,D
    OR E
    JR NZ,ata_complete
    JR ata_bad
ata_exit:
    POP HL
    POP DE
    POP BC
    RET
ata_dest:
    DW 0
ata_cmd:
    DB 0
