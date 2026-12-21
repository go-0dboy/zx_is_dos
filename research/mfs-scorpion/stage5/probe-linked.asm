; Lab04, independent read-only MFS lookup; runs in fixed RAM, no ROM/RAM banking.
; Input #9002 drive index 0..3, #9003 logical track 0..159, #9004 sector 0..15. Status #9000 A5 = read completed (not filesystem validity).
; E1 ATA, E2 bad MBR, E3 mount/CRC, E4 bounds, E5 collection not found,
; E6 disk not found/malformed. #9001 checkpoint, outputs 9010/9020/9030/9040.
org $8000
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
    ret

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

; NemoIDE read-only LBA28 driver. DE:HL = LBA, BC = destination (512 bytes).
; Preserves BC/DE/HL. Carry = invalid address, device error or timeout.
; Caller must provide a writable 512-byte buffer, prevent paging/IRQ reentry.
ata_read:
    LD A,$20
    JR ata_command
; IDENTIFY DEVICE, destination BC. DE:HL must be 0.
ata_identify:
    LD A,$EC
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
db 136,145,169,129,202,177,235,161,12,209,45,193,78,241,111,225
db 128,16,161,0,194,48,227,32,4,80,37,64,70,112,103,96
db 185,131,152,147,251,163,218,179,61,195,28,211,127,227,94,243
db 177,2,144,18,243,34,210,50,53,66,20,82,119,98,86,114
db 234,181,203,165,168,149,137,133,110,245,79,229,44,213,13,197
db 226,52,195,36,160,20,129,4,102,116,71,100,36,84,5,68
db 219,167,250,183,153,135,184,151,95,231,126,247,29,199,60,215
db 211,38,242,54,145,6,176,22,87,102,118,118,21,70,52,86
db 76,217,109,201,14,249,47,233,200,153,233,137,138,185,171,169
db 68,88,101,72,6,120,39,104,192,24,225,8,130,56,163,40
db 125,203,92,219,63,235,30,251,249,139,216,155,187,171,154,187
db 117,74,84,90,55,106,22,122,241,10,208,26,179,42,146,58
db 46,253,15,237,108,221,77,205,170,189,139,173,232,157,201,141
db 38,124,7,108,100,92,69,76,162,60,131,44,224,28,193,12
db 31,239,62,255,93,207,124,223,155,175,186,191,217,143,248,159
db 23,110,54,126,85,78,116,94,147,46,178,62,209,14,240,30

; Lab05 experimental RAM bridge from #1E6D, A/B only, read-only.
; Incoming native ROM already pushed BC and HL; DE = track/sector.
; System variables / parser workspace reserved by harness.
pad $8700
bridge:
    di
    pop hl
    pop bc
    ld (bridge_dest),hl
    ld a,b
    ld (bridge_count),a
    ld a,($5cce)
    or a
    jp nz,bridge_denied
    ld a,b
    or a
    jp z,bridge_ok
    ; Entire destination span must lie within #6000..#7FFF.
    ld a,h
    cp $60
    jp c,bridge_denied
    cp $80
    jp nc,bridge_denied
    ld a,b
    cp 33
    jp nc,bridge_denied
    ld d,b
    ld e,0
    add hl,de
    ld de,$8000
    or a
    sbc hl,de
    jr c,bridge_range_ok
    jp nz,bridge_denied
bridge_range_ok:
    ld a,($5cf6)
    ld ($9002),a
    ld hl,($5cf4)
    ld a,h
    ld ($9003),a
    ld a,l
    ld ($9004),a
bridge_sector:
    call $8000
    cp $a5
    jr nz,bridge_fail
    ld hl,$b000
    ld de,(bridge_dest)
    ld bc,256
    ldir
    ld (bridge_dest),de
    ld hl,$9004
    inc (hl)
    ld a,(hl)
    cp 16
    jr nz,bridge_advance
    xor a
    ld (hl),a
    ld hl,$9003
    inc (hl)
bridge_advance:
    ld a,($9003)
    ld h,a
    ld a,($9004)
    ld l,a
    ld ($5cf4),hl
    ld hl,bridge_count
    dec (hl)
    jr nz,bridge_sector
bridge_ok:
    xor a
    ld ($5d0f),a
    ld a,$a5
    ld ($9100),a
    jp $3d30
bridge_denied:
    ld a,$e8
bridge_fail:
    ld ($9100),a
    ; map parser/guard failures to existing API error 6 (disk error)
    ld a,6
    ld ($5d0f),a
    jp $3d30
bridge_dest:
    dw 0
bridge_count:
    db 0
