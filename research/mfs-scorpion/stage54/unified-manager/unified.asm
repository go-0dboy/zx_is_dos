; Lab54 unified Copy, derived from verified Lab46 reader/writer.
; Input #4702 collection slot, #4703 disk slot, #4704=59h confirms.
; Direction #ACE6: 0 FDD->MFS, 1 MFS->FDD; other values refused.
; Snapshot #4720..#473F; outputs #4700 status, #4701 tracks, #4706 verified,
; #4708/#470C validated [lo,hi); #4710 FDC reason.
; Executed in bitmap RAM #4000..#46FF, RAM0 buffers #C000..#E3FF,
; returns via #A803, no TR-DOS sysvar changes.
org $4000
    di
    ld sp,$bff0
    xor a
    ld ($4700),a
    ld ($4701),a
    ld (write_enabled),a
    ld hl,0
    ld ($4706),hl
    ld ($4708),hl
    ld ($470a),hl
    ld ($470c),hl
    ld ($470e),hl
    ld a,($4702)
    cp 63
    jp nc,error_selection
    ld a,($4703)
    cp 63
    jp nc,error_selection
    ld de,0
    ld hl,0
    ld bc,$e000
    call ata_identify
    jp c,error_ata
    ld a,($e063)
    bit 1,a
    jp z,error_ata
    ld hl,($e078)
    ld de,($e07a)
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
    ld bc,$e000
    call checked_read
    jp c,error_ata
    ld hl,($e1fe)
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
    ld hl,$e1be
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
    call index_limits
    jp c,error_bounds
    ld bc,$e000
    call read_pair
    jp c,error_ata
    ld hl,($e3fe)
    ld de,$aa54
    or a
    sbc hl,de
    jp nz,error_collection
    xor a
    ld (table_mode),a
    ld a,($4702)
    ld (wanted),a
    call validate_table
    jp c,error_bounds
    ld a,(found)
    or a
    jp z,error_selection
    call restore_chosen
    call index_limits
    jp c,error_bounds
    ld bc,$e000
    call read_pair
    jp c,error_ata
    ld hl,($e3fc)
    ld de,$5254
    or a
    sbc hl,de
    jp nz,error_disk
    ld hl,($e3fe)
    ld de,$aa54
    or a
    sbc hl,de
    jp nz,error_disk
    ld a,1
    ld (table_mode),a
    ld a,($4703)
    ld (wanted),a
    call validate_table
    jp c,error_bounds
    ld a,(found)
    or a
    jp z,error_selection
    ; Preserve chosen end and start; header is separate, never written.
    call restore_chosen
    ld hl,(span_end)
    ld ($470c),hl
    ld (write_hi),hl
    ld hl,(span_end+2)
    ld ($470e),hl
    ld (write_hi+2),hl
    ld hl,(span_start)
    ld de,(span_start+2)
    inc hl
    ld a,h
    or l
    jr nz,write_range
    inc de
write_range:
    ld ($4708),hl
    ld ($470a),de
    ld (write_lo),hl
    ld (write_lo+2),de
    ld (current_lba),hl
    ld (current_lba+2),de
    ; Require zero header, as observed in Lab07. Unknown header formats rejected.
    ld hl,(span_start)
    ld de,(span_start+2)
    ld bc,$e000
    call checked_read
    jp c,error_ata
    ld hl,$e000
    ld bc,512
header_check:
    ld a,(hl)
    or a
    jp nz,error_header
    inc hl
    dec bc
    ld a,b
    or c
    jr nz,header_check
    ld a,($4704)
    cp $59
    jp nz,preflight_only
    ; Both directions use one validated snapshot and driver.
    ld a,($ace6)
    cp 2
    jp nc,error_selection
    or a
    jp nz,reverse_init
    ; Confirmation is an explicit input to this standalone probe, not a menu.
    ld a,$59
    ld (write_enabled),a
    xor a
    ld (track),a
copy_track:
    ; Separate experimental ROM trampoline. No TR-DOS BIOS calls.
    ld a,(track)
    ld hl,$c000
    call $3d88
    ld ($4710),a
    jp c,error_fdd
    ld a,(track)
    or a
    jr nz,track_ready
    ; Recognize the known 80-cylinder DS TR-DOS service bytes, not arbitrary disk formats.
    ld a,($c8e3)
    cp $16
    jp nz,error_fdd
    ld a,($c8e7)
    cp $10
    jp nz,error_fdd
track_ready:
    ld hl,$c000
    ld (source_ptr),hl
    ld a,8
    ld (left_in_track),a
write_loop:
    ld hl,(current_lba)
    ld de,(current_lba+2)
    ld bc,(source_ptr)
    call checked_write
    jp c,error_write
    ; Read each destination sector back and compare the entire 512 bytes.
    ld hl,(current_lba)
    ld de,(current_lba+2)
    ld bc,$d000
    call checked_read
    jp c,error_verify
    ld hl,(source_ptr)
    ld de,$d000
    ld bc,512
verify_loop:
    ld a,(de)
    cp (hl)
    jp nz,error_verify
    inc hl
    inc de
    dec bc
    ld a,b
    or c
    jr nz,verify_loop
    ld hl,($4706)
    inc hl
    ld ($4706),hl
    ld hl,(current_lba)
    inc hl
    ld (current_lba),hl
    ld a,h
    or l
    jr nz,lba_incremented
    ld hl,(current_lba+2)
    inc hl
    ld (current_lba+2),hl
lba_incremented:
    ld hl,(source_ptr)
    ld bc,512
    add hl,bc
    ld (source_ptr),hl
    ld a,(left_in_track)
    dec a
    ld (left_in_track),a
    jr nz,write_loop
    jp track_complete
reverse_init:
    ; Reverse mode. HDD read-only, whole destination track is checked before overwrite.
    xor a
    ld (track),a
reverse_track:
    ; Check physical destination sector lengths/CRC without modifying the disk.
    ld a,(track)
    ld hl,$d000
    call $3d88
    ld ($4710),a
    jp c,error_fdd
    ld a,(track)
    or a
    jr nz,read_hdd_track
    ld a,($d8e3)
    cp $16
    jp nz,error_fdd
    ld a,($d8e7)
    cp $10
    jp nz,error_fdd
    ld hl,$d8f5
    ld de,boot_label
    ld b,8
boot_test:
    ld a,(de)
    cp (hl)
    jr nz,read_hdd_track
    inc hl
    inc de
    djnz boot_test
    jp error_fdd
boot_label:
    db 77,70,83,32,76,65,66,32

read_hdd_track:
    ld hl,$c000
    ld (source_ptr),hl
    ld a,8
    ld (left_in_track),a
reverse_read_loop:
    ld hl,(current_lba)
    ld de,(current_lba+2)
    ld bc,(source_ptr)
    call checked_read
    jp c,error_ata
    ld hl,(current_lba)
    inc hl
    ld (current_lba),hl
    ld a,h
    or l
    jr nz,reverse_lba_ok
    ld hl,(current_lba+2)
    inc hl
    ld (current_lba+2),hl
reverse_lba_ok:
    ld hl,(source_ptr)
    ld bc,512
    add hl,bc
    ld (source_ptr),hl
    ld a,(left_in_track)
    dec a
    ld (left_in_track),a
    jr nz,reverse_read_loop
    ld a,(track)
    or a
    jr nz,reverse_write
    ld a,($c8e3)
    cp $16
    jp nz,error_fdd
    ld a,($c8e7)
    cp $10
    jp nz,error_fdd
reverse_write:
    ld a,($4704)
    cp $59
    jp nz,error_write
    ld a,(track)
    ld hl,$c000
    call $3d8b
    ld ($4710),a
    jp c,error_write
    ld a,(track)
    ld hl,$d000
    call $3d88
    ld ($4710),a
    jp c,error_verify
    ld hl,$c000
    ld de,$d000
    ld bc,4096
reverse_verify:
    ld a,(de)
    cp (hl)
    jp nz,error_verify
    inc hl
    inc de
    dec bc
    ld a,b
    or c
    jr nz,reverse_verify
    ld hl,($4706)
    ld bc,8
    add hl,bc
    ld ($4706),hl
track_complete:
    ld a,(track)
    inc a
    ld (track),a
    ld ($4701),a
    cp 160
    jr z,copy_complete
    ld a,(write_enabled)
    or a
    jp nz,copy_track
    jp reverse_track
copy_complete:
    ; Confirm exact exclusive end and 1280 verified sectors.
    ld hl,(current_lba)
    ld de,($470c)
    or a
    sbc hl,de
    jp nz,error_write
    ld hl,(current_lba+2)
    ld de,($470e)
    or a
    sbc hl,de
    jp nz,error_write
    ld hl,($4706)
    ld de,1280
    or a
    sbc hl,de
    jp nz,error_verify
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
error_disk:
    ld a,$e6
    jr finish
error_fdd:
    ld a,$e7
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
error_header:
    ld a,$eb
finish:
    ld ($4700),a
    xor a
    ld (write_enabled),a
    di
halt_loop:
    jp $a803

; Strict write policy, not a claim that arbitrary legal MFS tables must be sorted.
; Require all active descriptors within containing span and sorted/no overlap.
; In collections every active record must be type 01 and length 1281.
; type 00 skipped even if inactive descriptor carries metadata, as actual ProfROM does.
validate_table:
    ld hl,$e000
    ld (scan_ptr),hl
    xor a
    ld (found),a
    ld (slot),a
table_loop:
    ld hl,(scan_ptr)
    ld a,(hl)
    or a
    jp z,table_next
    ld (entry_type),a
    ld a,(table_mode)
    or a
    jr nz,only_disk
    ld a,(entry_type)
    cp 1
    jr z,table_span
    cp 3
    jr z,table_span
    cp $83
    jr z,table_span
    cp 4
    jr z,table_span
    scf
    ret
only_disk:
    ld a,(entry_type)
    cp 1
    jr z,table_span
    scf
    ret
table_span:
    inc hl
    call load_descriptor_span
    call verify_span
    ret c
    ld a,(table_mode)
    or a
    jr z,table_length_ok
    ld hl,(span_len+2)
    ld a,h
    or l
    jr nz,invalid_table
    ld hl,(span_len)
    ld de,$0501
    or a
    sbc hl,de
    jr nz,invalid_table
table_length_ok:
    call advance_range
    ld a,(wanted)
    ld hl,slot
    cp (hl)
    jr nz,table_next
    ld a,(entry_type)
    cp 1
    jr nz,table_next
    ld hl,(scan_ptr)
    ld de,$4720
    ld a,(table_mode)
    or a
    jr z,copy_snapshot
    ld de,$4730
copy_snapshot:
    ld b,16
copy_match:
    ld a,(de)
    cp (hl)
    jp nz,invalid_table
    inc de
    inc hl
    djnz copy_match
    call save_chosen
table_next:
    ld hl,(scan_ptr)
    ld de,16
    add hl,de
    ld (scan_ptr),hl
    ld a,(slot)
    inc a
    ld (slot),a
    cp 63
    jp nz,table_loop
    or a
    ret
invalid_table:
    scf
    ret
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

; Single-sector write guard: immutable validated [lo,hi), confirmation, LBA28.
checked_write:
    ld a,(write_enabled)
    cp $59
    jr nz,guard_fail
    push bc
    push de
    push hl
    ld bc,(write_lo)
    or a
    sbc hl,bc
    ld h,d
    ld l,e
    ld bc,(write_lo+2)
    sbc hl,bc
    pop hl
    pop de
    pop bc
    jr c,guard_fail
    push bc
    push de
    push hl
    ld bc,(write_hi)
    or a
    sbc hl,bc
    ld h,d
    ld l,e
    ld bc,(write_hi+2)
    sbc hl,bc
    pop hl
    pop de
    pop bc
    jr nc,guard_fail
    jp ata_write
guard_fail:
    scf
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
write_enabled:
    db 0
write_lo:
    dw 0
    dw 0
write_hi:
    dw 0
    dw 0
current_lba:
    dw 0
    dw 0
track:
    db 0
source_ptr:
    dw 0
left_in_track:
    db 0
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


