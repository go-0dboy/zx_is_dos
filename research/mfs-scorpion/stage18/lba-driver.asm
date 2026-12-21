; Lab18 experimental resident: preserve public wrappers and BREAK service.
; Master LBA28 only. On first INIT scan MFS and verify volume metadata.
; C=active type83, D..H=ready type03 in table order. A/B never assigned.
; Map is immutable until driver reloaded. No live media change support.
org $1465
new_init:
    cp $fe
    jr z,keep_device
    ld (pending),a
    ld a,$ff
    ld (active),a
    push bc
    push de
    push hl
    ld a,(scan_state)
    cp $a5
    jr z,init_mapped
    or a
    jr nz,init_fail
    call scan
    jr c,init_fail
init_mapped:
    ld a,(pending)
    call map_addr
    jr c,init_fail
    ld a,(pending)
    ld (active),a
    pop hl
    pop de
    pop bc
    xor a
    ret
init_fail:
    pop hl
    pop de
    pop bc
reject:
    ld a,7
    scf
    ret
keep_device:
    push hl
    push bc
    ld a,(active)
    call map_addr
    pop bc
    pop hl
    jr c,reject
    xor a
    ret

; input A=dev. Returns HL=entry if valid, else carry.
map_addr:
    cp 2
    jr c,map_bad
    cp 8
    jr nc,map_bad
    add a,a
    add a,a
    add a,a
    ld c,a
    ld b,0
    ld hl,device_map
    add hl,bc
    push hl
    ld bc,7
    add hl,bc
    ld a,(hl)
    pop hl
    or a
    ret nz
map_bad:
    scf
    ret

new_read:
    xor a
    jr rw
new_write:
    ld a,1
rw:
    ld (operation),a
    ; Retain old BREAK/kernel service and its ABI.
    call $126f
    ret c
    di
    ld a,(scan_state)
    cp $a5
    jp nz,reject
    ld a,b
    or a
    jp z,reject
    ld (blocks_left),a
    ld (user_ptr),hl
    ld (logical),de
    ; Verify non-overflowing buffer interval and no overlap with resident.
    ld a,h
    cp $40
    jp c,reject
    ld l,0
    ld h,b
    ld de,(user_ptr)
    add hl,de
    jp c,reject
    ld bc,$1000
    or a
    sbc hl,bc
    jr c,buffer_ok
    jr z,buffer_ok
    ld hl,(user_ptr)
    ld bc,resident_end
    or a
    sbc hl,bc
    jp c,reject
buffer_ok:
    ld a,(active)
    call map_addr
    jp c,reject
    ld de,current_start
    ld bc,6
    ldir
    ld hl,(logical)
    ld a,(blocks_left)
    ld c,a
    ld b,0
    add hl,bc
    jp c,reject
    ld bc,(current_limit)
    or a
    sbc hl,bc
    jr c,rw_loop
    jp nz,reject
rw_loop:
    ld hl,(logical)
    ld a,l
    and 1
    ld (half),a
    srl h
    rr l
    ld bc,(current_start)
    add hl,bc
    ld de,(current_start+2)
    jr nc,rw_lba
    inc de
rw_lba:
    ld (io_lba),hl
    ld (io_lba+2),de
    ld bc,sector_buf
    call checked_read
    jp c,reject
    ld hl,sector_buf
    ld a,(half)
    or a
    jr z,rw_half
    inc h
rw_half:
    ld de,(user_ptr)
    ld bc,256
    ld a,(operation)
    or a
    jr z,rw_copy
    ex de,hl
rw_copy:
    ldir
    ld a,(operation)
    or a
    jr z,rw_next
    ld hl,(io_lba)
    ld de,(io_lba+2)
    ld bc,sector_buf
    call ata_write
    jp c,reject
rw_next:
    ld hl,(user_ptr)
    inc h
    ld (user_ptr),hl
    ld hl,(logical)
    inc hl
    ld (logical),hl
    ld a,(blocks_left)
    dec a
    ld (blocks_left),a
    jr nz,rw_loop
    ld hl,(user_ptr)
    ld de,(logical)
    xor a
    ret

; Scan one MFS primary; fail closed. Read only until normal device I/O.
scan:
    ld a,$e1
    ld (scan_state),a
    ld hl,device_map
    ld de,device_map+1
    ld bc,63
    ld (hl),0
    ldir
    ld hl,0
    ld de,0
    ld bc,sector_buf
    call ata_identify
    jp c,scan_bad
    ld a,(sector_buf+99)
    bit 1,a
    jp z,scan_bad
    ld hl,(sector_buf+120)
    ld de,(sector_buf+122)
    ld (capacity),hl
    ld (capacity+2),de
    ld a,d
    cp $10
    jp nc,scan_bad
    or e
    or h
    or l
    jp z,scan_bad
    ld hl,0
    ld de,0
    ld bc,sector_buf
    call checked_read
    jp c,scan_bad
    ld hl,(sector_buf+510)
    ld de,$aa55
    or a
    sbc hl,de
    jp nz,scan_bad
    ld a,(sector_buf+446)
    or a
    jr z,mbr_flag_good
    cp $80
    jp nz,scan_bad
mbr_flag_good:
    ld a,(sector_buf+450)
    cp $53
    jp nz,scan_bad
    ld hl,sector_buf+462
    ld b,48
mbr_empty:
    ld a,(hl)
    or a
    jp nz,scan_bad
    inc hl
    djnz mbr_empty
    ld hl,32
    ld (range_lo),hl
    ld hl,0
    ld (range_lo+2),hl
    ld hl,(capacity)
    ld (range_hi),hl
    ld hl,(capacity+2)
    ld (range_hi+2),hl
    ld hl,sector_buf+454
    call load_span
    call verify_span
    jp c,scan_bad
    ; Save parent bounds, ensure root not at reserved service sector 58.
    ld hl,(span_start)
    ld de,(span_start+2)
    ld a,d
    or e
    jr nz,root_address_ok
    ld bc,57
    or a
    sbc hl,bc
    jp z,scan_bad
    dec bc
    ; separately check 58
    ld hl,(span_start)
    ld bc,58
    or a
    sbc hl,bc
    jp z,scan_bad
root_address_ok:
    ; Validate the two MOA service records using the Lab04 byte-indexed CRC.
    ld hl,2
    ld de,0
    ld bc,sector_buf
    call checked_read
    jp c,scan_bad
    call check_mount_crc
    jp c,scan_bad
    ld hl,58
    ld de,0
    ld bc,sector_buf
    call checked_read
    jp c,scan_bad
    call check_mount_crc
    jp c,scan_bad
    call index_limits
    jp c,scan_bad
    ld bc,root_buf
    call read_pair
    jp c,scan_bad
    ld hl,(root_buf+1022)
    ld de,$aa54
    or a
    sbc hl,de
    jp nz,scan_bad
    ld hl,root_buf+1008
    ld b,14
tail_zero:
    ld a,(hl)
    or a
    jp nz,scan_bad
    inc hl
    djnz tail_zero
    ld hl,root_buf
    ld (scan_ptr),hl
    ld a,63
    ld (remaining),a
    xor a
    ld (empty_seen),a
    ld (active_seen),a
    ld (skipped),a
    ld (slot_index),a
    ld a,3
    ld (next_dev),a
root_loop:
    ld hl,(scan_ptr)
    ld a,(hl)
    or a
    jp z,root_empty
    ld (part_type),a
    ld a,(empty_seen)
    or a
    jp nz,scan_bad
    ld a,(part_type)
    cp 1
    jr z,root_type_ok
    cp 3
    jr z,root_type_ok
    cp $83
    jr z,root_type_ok
    cp 4
    jp nz,scan_bad
root_type_ok:
    ld de,5
    add hl,de
    ld a,(hl)
    or a
    jp nz,scan_bad
    ld hl,(scan_ptr)
    inc hl
    call load_descriptor_span
    call verify_span
    jp c,scan_bad
    call advance_range
    ld a,(part_type)
    cp 4
    jp z,root_next
    ; Refuse any data partition beginning below LBA59.
    ld hl,(span_start+2)
    ld a,h
    or l
    jr nz,not_reserved
    ld hl,(span_start)
    ld bc,59
    or a
    sbc hl,bc
    jp c,scan_bad
not_reserved:
    ld a,(part_type)
    cp 1
    jp z,root_next
    cp $83
    jr nz,check_size
    ld a,(active_seen)
    or a
    jp nz,scan_bad
    inc a
    ld (active_seen),a
check_size:
    ld hl,(span_len+2)
    ld a,h
    or l
    jp nz,skip_volume
    ld hl,(span_len)
    ld a,l
    and 3
    jp nz,skip_volume
    add hl,hl
    jp c,skip_volume
    ld a,h
    or l
    jp z,skip_volume
    ld (part_blocks),hl
    ; Require actual on-disk FS metadata, or explicitly chosen blank maintenance slot.
    call volume_ready
    jr nc,ready_volume
    ld a,(part_type)
    cp 3
    jp nz,skip_volume
    ld a,(maintenance_slot)
    ld b,a
    ld a,(slot_index)
    cp b
    jp nz,skip_volume
    ; Do not expose nonblank or corrupt volume in maintenance mode:
    ; scan every physical sector and reject any nonzero byte.
    call blank_volume
    jp c,skip_volume
    ld a,2
    ld (volume_state),a
    jr assign_volume
ready_volume:
    ld a,1
    ld (volume_state),a
assign_volume:
    ld a,(part_type)
    cp $83
    jr nz,assign_regular
    ld a,2
    jr store_volume
assign_regular:
    ld a,(next_dev)
    cp 8
    jp nc,skip_volume
    inc a
    ld (next_dev),a
    dec a
store_volume:
    ; map entry = LBA32, blocks16, slot, state
    add a,a
    add a,a
    add a,a
    ld c,a
    ld b,0
    ld hl,device_map
    add hl,bc
    ex de,hl
    ld hl,span_start
    ld bc,4
    ldir
    ld hl,(part_blocks)
    ld a,l
    ld (de),a
    inc de
    ld a,h
    ld (de),a
    inc de
    ld a,(slot_index)
    ld (de),a
    inc de
    ld a,(volume_state)
    ld (de),a
    jr root_next
skip_volume:
    ld a,(skipped)
    inc a
    ld (skipped),a
    jr root_next
root_empty:
    ld b,16
empty_loop:
    ld a,(hl)
    or a
    jp nz,scan_bad
    inc hl
    djnz empty_loop
    ld a,1
    ld (empty_seen),a
root_next:
    ld hl,(scan_ptr)
    ld bc,16
    add hl,bc
    ld (scan_ptr),hl
    ld a,(slot_index)
    inc a
    ld (slot_index),a
    ld a,(remaining)
    dec a
    ld (remaining),a
    jp nz,root_loop
    ld a,(device_map+23)
    cp 1
    jp nz,scan_bad
    ; Construct compatibility geometry: virtual units of 8 logical blocks.
    ; CREATE.COM reads these header words, actual I/O never uses them.
    ld hl,0
    ld (virtual_pos),hl
    ld hl,$0401
    ld ($1010),hl
    ld hl,8
    ld ($1022),hl
    ld a,0
    ld (legacy_dev),a
legacy_loop:
    ld a,(legacy_dev)
    add a,a
    ld c,a
    ld b,0
    ld hl,$1012
    add hl,bc
    ld de,(virtual_pos)
    ld (hl),e
    inc hl
    ld (hl),d
    ld a,(legacy_dev)
    call map_addr
    jr c,legacy_next
    ld bc,4
    add hl,bc
    ld e,(hl)
    inc hl
    ld d,(hl)
    srl d
    rr e
    srl d
    rr e
    srl d
    rr e
    ld hl,(virtual_pos)
    add hl,de
    jp c,scan_bad
    ld (virtual_pos),hl
legacy_next:
    ld a,(legacy_dev)
    inc a
    ld (legacy_dev),a
    cp 8
    jr nz,legacy_loop
    ld hl,(virtual_pos)
    ld ($1024),hl
    ld a,$a5
    ld (scan_state),a
    or a
    ret
scan_bad:
    ld a,$e4
    ld (scan_state),a
    scf
    ret

; Structural readiness check for observed contiguous iS-DOS Classic/Chic profile.
; Not a full FS checker. Header and root must agree; interrupted format is rejected.
volume_ready:
    ld hl,(span_start)
    ld de,(span_start+2)
    ld bc,sector_buf
    call checked_read
    jp c,volume_bad
    ld hl,sector_buf+13
    ld a,(hl)
    cp 68
    jp nz,volume_bad
    inc hl
    ld a,(hl)
    cp 83
    jp nz,volume_bad
    inc hl
    ld a,(hl)
    cp 75
    jp nz,volume_bad
    ld hl,(sector_buf+30)
    ld de,$2a43
    or a
    sbc hl,de
    jp nz,volume_bad
    ld hl,(sector_buf+18)
    ld (fs_size),hl
    ld de,7
    or a
    sbc hl,de
    jp c,volume_bad
    ld hl,(part_blocks)
    ld de,(fs_size)
    or a
    sbc hl,de
    jp c,volume_bad
    ld hl,(sector_buf+20)
    ld de,3
    or a
    sbc hl,de
    jp nz,volume_bad
    ld a,(sector_buf+24)
    or a
    jp z,volume_bad
    ld (root_blocks),a
    ld e,a
    ld d,0
    ld hl,3
    add hl,de
    ld de,(fs_size)
    or a
    sbc hl,de
    jp nc,volume_bad
    ; All header, bitmap and recorded root-dir blocks allocated.
    ld a,(root_blocks)
    ld c,a
    ld b,0
    inc bc
    inc bc
    inc bc
    ld hl,sector_buf+256
    ld d,$80
vol_bitmap:
    ld a,(hl)
    and d
    jp z,volume_bad
    ld a,d
    rrca
    ld d,a
    jr nc,vol_bitmap_next
    inc hl
vol_bitmap_next:
    dec bc
    ld a,b
    or c
    jr nz,vol_bitmap
    ld hl,(span_start)
    ld de,(span_start+2)
    inc hl
    ld a,h
    or l
    jr nz,vol_root_read
    inc de
vol_root_read:
    ld bc,sector_buf
    call checked_read
    jp c,volume_bad
    ld hl,sector_buf+256
    ld de,root_name
    ld b,12
vol_root_name:
    ld a,(de)
    cp (hl)
    jp nz,volume_bad
    inc de
    inc hl
    djnz vol_root_name
    ld a,(sector_buf+270)
    or a
    jp nz,volume_bad
    ld a,(root_blocks)
    ld b,a
    ld a,(sector_buf+271)
    cp b
    jp nz,volume_bad
    ld a,(sector_buf+272)
    or a
    jp nz,volume_bad
    ld hl,(sector_buf+273)
    ld de,3
    or a
    sbc hl,de
    jp nz,volume_bad
    ld hl,sector_buf+288
    ld de,device_name
    ld b,12
vol_device:
    ld a,(de)
    cp (hl)
    jp nz,volume_bad
    inc de
    inc hl
    djnz vol_device
    ld hl,(sector_buf+302)
    ld de,768
    or a
    sbc hl,de
    jp nz,volume_bad
    ld a,(sector_buf+304)
    or a
    jp nz,volume_bad
    ld hl,(sector_buf+305)
    ld a,h
    or l
    jp nz,volume_bad
    or a
    ret
volume_bad:
    scf
    ret

blank_volume:
    ld hl,(span_start)
    ld de,(span_start+2)
blank_sector:
    ld bc,sector_buf
    call checked_read
    ret c
    push hl
    push de
    ld hl,sector_buf
    ld bc,512
blank_byte:
    ld a,(hl)
    or a
    jr nz,blank_no
    inc hl
    dec bc
    ld a,b
    or c
    jr nz,blank_byte
    pop de
    pop hl
    inc hl
    ld a,h
    or l
    jr nz,blank_inc
    inc de
blank_inc:
    ld bc,(span_end)
    or a
    sbc hl,bc
    add hl,bc
    jr nz,blank_sector
    push hl
    ld h,d
    ld l,e
    ld bc,(span_end+2)
    or a
    sbc hl,bc
    pop hl
    jr nz,blank_sector
    or a
    ret
blank_no:
    pop de
    pop hl
    scf
    ret

root_name:
    db 255,46,32,32,32,32,32,32,32,32,32,$e1
device_name:
    db 100,101,118,105,99,101,32,32,115,121,115,255
scan_state:
    db 0
active:
    db 255
pending:
    db 255
maintenance_slot:
    db 255
empty_seen:
    db 0
active_seen:
    db 0
skipped:
    db 0
slot_index:
    db 0
remaining:
    db 0
next_dev:
    db 0
part_type:
    db 0
volume_state:
    db 0
root_blocks:
    db 0
legacy_dev:
    db 0
scan_ptr:
    dw 0
part_blocks:
    dw 0
fs_size:
    dw 0
virtual_pos:
    dw 0
device_map:
    defs 64
current_start:
    dw 0
    dw 0
current_limit:
    dw 0
logical:
    dw 0
user_ptr:
    dw 0
io_lba:
    dw 0
    dw 0
operation:
    db 0
blocks_left:
    db 0
half:
    db 0

advance_range:
    ld hl,(span_end)
    ld (range_lo),hl
    ld hl,(span_end+2)
    ld (range_lo+2),hl
    ret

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
ata_dest: DW 0
ata_cmd: DB 0


check_mount_crc:
    ld hl,(sector_buf+510)
    ld de,$4155
    or a
    sbc hl,de
    jr nz,crc_bad
    ld hl,sector_buf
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

crc_table:
    db 0,0,33,16,66,32,99,48,132,64,165,80,198,96,231,112
    db 8,129,41,145,74,161,107,177,140,193,173,209,206,225,239,241
    db 49,18,16,2,115,50,82,34,181,82,148,66,247,114,214,98
    db 57,147,24,131,123,179,90,163,189,211,156,195,255,243,222,227
    db 98,36,67,52,32,4,1,20,230,100,199,116,164,68,133,84
    db 106,165,75,181,40,133,9,149,238,229,207,245,172,197,141,213
    db 83,54,114,38,17,22,48,6,215,118,246,102,149,86,180,70
    db 91,183,122,167,25,151,56,135,223,247,254,231,157,215,188,199
    db 196,72,229,88,134,104,167,120,64,8,97,24,2,40,35,56
    db 204,201,237,217,142,233,175,249,72,137,105,153,10,169,43,185
    db 245,90,212,74,183,122,150,106,113,26,80,10,51,58,18,42
    db 253,219,220,203,191,251,158,235,121,155,88,139,59,187,26,171
    db 166,108,135,124,228,76,197,92,34,44,3,60,96,12,65,28
    db 174,237,143,253,236,205,205,221,42,173,11,189,104,141,73,157
    db 151,126,182,110,213,94,244,78,19,62,50,46,81,30,112,14
    db 159,255,190,239,221,223,252,207,27,191,58,175,89,159,120,143
    db 136
root_buf:
    defs 1024
sector_buf:
    defs 512
resident_end:
