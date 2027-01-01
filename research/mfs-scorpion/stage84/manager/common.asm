; Lab77: existing common block at the same address, fixed ATA completion and appended shared FLUSH.
org $9400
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
    LD C,$F0 ; B=$80 after both transfer loops
    LD DE,0
ata_complete:
    IN A,(C)
    CP $FF
    JR Z,ata_bad
    BIT 7,A
    JR NZ,ata_wait_end
    AND $69 ; DRDY set, DF/DRQ/ERR clear
    CP $40
    JR NZ,ata_bad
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

; Common cache barrier. On legacy IDENTIFY without E7 leave CY clear.
flush_if_supported:
    call flush_supported
    ret nz
ata_flush:
    ; Master is still selected from the successful verified read.
    ld bc,$80f0
    ld a,$e7
    out (c),a
    in a,(c)
    in a,(c)
    in a,(c)
    in a,(c)
    ; 64 * 65536 status polls, >30s at 3.5 MHz; no unbounded wait.
    ld l,64
    ld de,0
flush_poll:
    in a,(c)
    cp $ff
    jr z,flush_error
    bit 7,a
    jr nz,flush_wait
    and $69
    cp $40
    ret z
    jr flush_error
flush_wait:
    dec de
    ld a,d
    or e
    jr nz,flush_poll
    dec l
    jr nz,flush_poll
flush_error:
    scf
    ret
flush_supported:
    ; IDENTIFY word 83: bit15=0, bit14=1, bit12=1.
    ld a,($474d)
    and $d0
    xor $50 ; also clears carry for legacy path
    ret

; scan_mbr's IDENTIFY buffer is reused by MBR read; capture the CHS words.
; Extended entry, not a replacement of the stable browser ATA ABI.
ata_identify_geometry:
    call ata_identify
    ret c
    push hl
    ld hl,($8806)
    ld (geo_heads),hl
    ld hl,($880c)
    ld (geo_spt),hl
    pop hl
    or a
    ret
geo_heads:
    dw 0
geo_spt:
    dw 0
geo_bpc:
    dw 0

; Legacy blank-MBR creator uses the same sector size and cache policy as
; the new manager. One IDENTIFY and one conditional barrier, no extra reads.
init_identify:
    call ata_identify_geometry
    ret c
    ld a,($88d5)
    and $d0
    cp $50
    jr z,init_bad_sector
    ld a,($88a7)
    ld ($474d),a
    or a
    ret
init_bad_sector:
    scf
    ret
init_barrier:
    call flush_if_supported
    jr c,init_flush_bad
    ld a,$a5
    jp $994a
init_flush_bad:
    xor a
    ld ($9994),a
    ld a,$e8
    jp $994a

; A root table can never overlap the MOA service sector (LBA58).
check_mfs_root:
    ld hl,(span_start+2)
    ld a,h
    or l
    ret nz
    ld hl,(span_start)
    ld de,57
    or a
    sbc hl,de
    jr c,service_ok
    ld a,h
    or a
    jr nz,service_ok
    ld a,l
    cp 2
    jr nc,service_ok
    ld a,$e4
    scf
    ret
; Non-PAD payload must never cover the reserved service sectors.
check_root_service:
    cp 4
    jr z,service_ok
    ld hl,(span_start+2)
    ld a,h
    or l
    ret nz
    ld hl,(span_start)
    ld de,59
    or a
    sbc hl,de
    ret
service_ok:
    or a
    ret

; Shared CHS validation and alignment, callable from UI and creator.
geometry_validate:
    ld hl,(geo_heads)
    ld a,h
    or a
    jr nz,geometry_invalid
    ld a,l
    or a
    jr z,geometry_invalid
    cp 17
    jr nc,geometry_invalid
    ld b,a
    ld de,(geo_spt)
    ld a,d
    or a
    jr nz,geometry_invalid
    ld a,e
    or a
    jr z,geometry_invalid
    cp 64
    jr nc,geometry_invalid
    ld hl,0
geometry_multiply:
    add hl,de
    djnz geometry_multiply
    ld (geo_bpc),hl
    or a
    ret
geometry_invalid:
    scf
    ret


geometry_align:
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

