; A drive, BC 576-byte explicit caller workspace. Result A=0 CY=0 validated header DE:HL;
; A=4 CY=0 empty; 1 bad argument, 2 ATA, 3 profile, 5 assignment, 6 tree invalid (CY=1).
; guest code is relocated at assembly. Caller owns code, workspace and >=192 bytes of stack.
entry:
    db $fd,$e5,$dd,$e5
    push af
    db $ed,$5f ; ld a,r: sample caller IFF2
    di
    push af ; preserve P/V (IFF2) across entire validation
    push bc
    db $dd,$21,0,0,$dd,$39
    db $dd,$7e,5
    cp 4
    jp nc,bad_arg
    ld h,b
    ld l,c
    ld a,h
    cp $40
    jp c,bad_arg
    ld de,575
    add hl,de
    jp c,bad_arg
    ; Exclude gate and code, inclusive end in HL.
    push hl
    ld de,$5cbf
    or a
    sbc hl,de
    pop hl
    jr c,check_code
    ld a,b
    cp $5c
    jp c,bad_arg
    jr nz,check_code
    ld a,c
    cp $c2
    jp c,bad_arg
check_code:
    push hl
    ld de,entry
    or a
    sbc hl,de
    pop hl
    jr c,check_stack
    push hl
    ld hl,module_end
    or a
    sbc hl,bc
    pop hl
    ; conservatively exclude equality at module_end
    jp nc,bad_arg
check_stack:
    push hl
    db $dd,$e5
    pop hl
    ld de,192
    or a
    sbc hl,de
    ld a,h
    cp $40
    jr nc,low_ok
    pop hl
    jp bad_arg
low_ok:
    ex de,hl
    pop hl
    or a
    sbc hl,de
    jr c,workspace_ok
    db $dd,$e5
    pop hl
    ld de,12
    add hl,de
    jp c,bad_arg
    or a
    sbc hl,bc
    jp nc,bad_arg
workspace_ok:
    ld h,b
    ld l,c
    ld de,512
    add hl,de
    push hl
    db $fd,$e1
db $fd,$71,55
db $fd,$70,56
    ld de,0
    ld hl,0
    ld a,3
    call $3d8e
    jr c,done
db $fd,$6e,55
db $fd,$66,56
push af
ld a,57
call context_de
pop af
    ld bc,4
    ldir
db $fd,$4e,55
db $fd,$46,56
    db $dd,$7e,5
    call sel_select
    jr c,done
    or a
    jr nz,done
db $fd,$75,12
db $fd,$74,13
db $fd,$73,14
db $fd,$72,15
db $fd,$6e,55
db $fd,$66,56
    ld de,22
    db $dd,$7e,5
    or a
    jr z,record_ready
record_loop:
    add hl,de
    dec a
    jr nz,record_loop
record_ready:
    ld de,10
    add hl,de
push af
ld a,0
call context_de
pop af
    ld bc,12
    ldir
    call validate_mount
    jr nc,valid
    ld a,6
    scf
    jr done
valid:
db $fd,$6e,12
db $fd,$66,13
db $fd,$5e,14
db $fd,$56,15
    xor a
    jr done
bad_arg:
    ld a,1
    scf
done:
    pop bc
    pop bc ; C = flags from LD A,R
    push af ; preserve status and carry
    bit 2,c
    jr z,return_di
    pop af
    pop bc
    db $dd,$e1,$fd,$e1
    ei
    ret
return_di:
    pop af
    pop bc
    db $dd,$e1,$fd,$e1
    ret

; Lab89 diagnostic: candidate resolution using the existing Lab87 MOA CRC and
; mount sel_record checks. Not a live validated MFS path or a TR-DOS hook.
; A=drive (0..3), BC=explicit caller-owned 512-byte workspace.
; A=0 CY=0 sel_mounted candidate, DE:HL=absolute header LBA; A=4 CY=0 sel_empty.
; A=1 sel_invalid argument, 2 ATA error, 3 profile error, 5 sel_invalid metadata; CY=1.
; IX/IY/SP/IFF preserved. No persistent RAM or CMOS. Workspace dirty on error.

sel_select:
    db $dd,$e5
    push af
    push bc
    db $dd,$21,0,0,$dd,$39 ; ix=sp
sel_read_sector:
    ld de,0
    ld hl,2
    ld a,2
    call ata_read
    jp c,sel_done
    ; CRC over 508 bytes, inherited from Lab87. HL=workspace.
    db $dd,$6e,0,$dd,$66,1
    ld de,$ffff
    ld bc,508
sel_crc_loop:
    ld a,(hl)
    xor e
    push hl
    push bc
    call crc_pair
    ld a,l
    xor d
    ld e,a
    ld d,h
    pop bc
    pop hl
    inc hl
    dec bc
    ld a,b
    or c
    jr nz,sel_crc_loop
    ld a,(hl)
    cp e
    jr nz,sel_invalid
    inc hl
    ld a,(hl)
    cp d
    jr nz,sel_invalid
    inc hl
    ld a,(hl)
    cp $55
    jr nz,sel_invalid
    inc hl
    ld a,(hl)
    cp $41
    jr nz,sel_invalid
    ; original 22-byte mount sel_record, same offsets as Lab02/Lab87.
    db $dd,$6e,0,$dd,$66,1
    ld de,22
    db $dd,$7e,3
    or a
    jr z,sel_record
sel_each:
    add hl,de
    dec a
    jr nz,sel_each
sel_record:
    ld a,(hl)
    or a
    jr nz,sel_mounted
    ld b,22
sel_empty:
    ld a,(hl)
    or a
    jr nz,sel_invalid
    inc hl
    djnz sel_empty
    ld a,4
    or a
    jr sel_done
sel_mounted:
    cp 1
    jr nz,sel_invalid
    inc hl
    ld e,(hl)
    inc hl
    ld d,(hl)
    inc hl
    ld c,(hl)
    inc hl
    ld b,(hl)
    ld a,b
    and $f0
    jr nz,sel_invalid
    ld a,b
    or c
    or d
    or e
    jr z,sel_invalid
    inc hl
    ld a,(hl)
    cp $80
    jr nz,sel_invalid
    inc hl
    ld a,(hl)
    cp 1
    jr nz,sel_invalid
    inc hl
    ld a,(hl)
    cp 5
    jr nz,sel_invalid
    inc hl
    ld a,(hl)
    inc hl
    or (hl)
    jr nz,sel_invalid
    ; Result header LBA DE:HL, not authorization for any data read.
    ex de,hl
    ld d,b
    ld e,c
    xor a
    jr sel_done
sel_invalid:
    ld a,5
    scf
    jr sel_done
sel_bad:
    ld a,1
    scf
sel_done:
    pop bc
    pop bc
    db $dd,$e1
    ret

; Strict read-only MBR, root and collection path validation.
; Reuse the Lab85 sorted, non-overlapping span policy. Part A, placed after API.
validate_mount:
db $fd,$6e,57
db $fd,$66,58
db $fd,$75,28
db $fd,$74,29
db $fd,$5e,59
db $fd,$56,60
db $fd,$73,30
db $fd,$72,31
    ld a,d
    cp $10
    jp nc,invalid
    or e
    or h
    or l
    jp z,invalid
    ld hl,0
    ld de,0
    call ata_read
    ret c
db $fd,$6e,55
db $fd,$66,56
    ld de,510
    add hl,de
    ld a,(hl)
    cp $55
    jp nz,invalid
    inc hl
    ld a,(hl)
    cp $aa
    jp nz,invalid
    ld hl,32
db $fd,$75,24
db $fd,$74,25
    ld hl,0
db $fd,$75,26
db $fd,$74,27
db $fd,$6e,55
db $fd,$66,56
    ld de,446
    add hl,de
db $fd,$75,44
db $fd,$74,45
    ld a,4
db $fd,$77,46
    xor a
db $fd,$77,47
mbr_loop:
db $fd,$6e,44
db $fd,$66,45
    ld a,(hl)
    or a
    jr z,mbr_flag
    cp $80
    jp nz,invalid
mbr_flag:
    ld de,4
    add hl,de
    ld a,(hl)
    or a
    jr z,mbr_next
db $fd,$77,49
    cp $53
    jr z,mbr_type
    cp $0b
    jr z,mbr_type
    cp $0c
    jp nz,invalid
mbr_type:
    ld de,4
    add hl,de
push af
ld a,32
call context_de
pop af
    ld bc,8
    ldir
    call verify_span
    ret c
db $fd,$7e,49
    cp $53
    jr nz,mbr_next
    call save_unique
    ret c
mbr_next:
    call next_record
    jr nz,mbr_loop
    call found_one
    ret c
    ; Root cannot cover service sectors 57/58.
db $fd,$6e,18
db $fd,$66,19
    ld a,h
    or l
    jr nz,root_service
db $fd,$6e,16
db $fd,$66,17
    ld de,56
    or a
    sbc hl,de
    jr c,root_service
    ld de,3
    or a
    sbc hl,de
    jp c,invalid
root_service:
    xor a
db $fd,$77,50
    call scan_index
    ret c
    ld a,1
db $fd,$77,50
    jp scan_index

; Full 63-slot table validation; no following stale or overlapping entries.
scan_sector:
db $fd,$6e,55
db $fd,$66,56
db $fd,$75,44
db $fd,$74,45
table_loop:

db $fd,$6e,44
db $fd,$66,45
    ld a,(hl)
    or a
    jp z,table_empty
db $fd,$77,49
db $fd,$7e,48
    or a
    jp nz,invalid
db $fd,$7e,49
    cp 1
    jr z,table_type
db $fd,$7e,50
    or a
    jp nz,invalid
db $fd,$7e,49
    cp 3
    jr z,table_type
    cp $83
    jr z,table_type
    cp 4
    jp nz,invalid
table_type:
    inc hl
push af
ld a,32
call context_de
pop af
    ld bc,4
    ldir
    inc hl
    ld c,4
    ldir
    call verify_span
    ret c
db $fd,$7e,49
    cp 4
    jr z,table_service_ok
db $fd,$6e,34
db $fd,$66,35
    ld a,h
    or l
    jr nz,table_service_ok
db $fd,$6e,32
db $fd,$66,33
    ld de,59
    or a
    sbc hl,de
    jp c,invalid
table_service_ok:
db $fd,$7e,50
    or a
    jr z,test_name
    ; All child entries must be type01 with the established size 1281.
db $fd,$6e,36
db $fd,$66,37
    ld de,1281
    or a
    sbc hl,de
    jp nz,invalid
db $fd,$6e,38
db $fd,$66,39
    ld a,h
    or l
    jp nz,invalid
db $fd,$6e,44
db $fd,$66,45
    ld de,5
    add hl,de
    ld a,(hl)
    or a
    jp nz,invalid
test_name:
db $fd,$6e,44
db $fd,$66,45
    ld de,10
    add hl,de
push af
ld a,0
call context_de
pop af
db $fd,$7e,50
    or a
    jr z,name_ready
push af
ld a,6
call context_de
pop af
name_ready:
    ld b,6
    call compare_bytes
    jr nz,table_next
db $fd,$7e,49
    cp 1
    jp nz,invalid
db $fd,$7e,50
    or a
    jr z,save_match
    ; Child must match both name and exact LBA from assignment.
push af
ld a,32
call context_hl
pop af
push af
ld a,12
call context_de
pop af
    ld b,4
    call compare_bytes
    jp nz,invalid
save_match:
    call save_unique
    ret c
    jr table_next
table_empty:
    ld b,16
empty_loop:
    ld a,(hl)
    or a
    jp nz,invalid
    inc hl
    djnz empty_loop
    ld a,1
db $fd,$77,48
table_next:
    call next_record
    jp nz,table_loop
    or a
    ret
compare_bytes:
    ld a,(de)
    cp (hl)
    ret nz
    inc hl
    inc de
    djnz compare_bytes
    ret

; 32-bit unsigned checked [start,end), sorted disjoint range.
verify_span:
db $fd,$6e,36
db $fd,$66,37
db $fd,$5e,38
db $fd,$56,39
    ld a,h
    or l
    or d
    or e
    jr z,invalid
db $fd,$4e,32
db $fd,$46,33
    add hl,bc
    ex de,hl
db $fd,$4e,34
db $fd,$46,35
    adc hl,bc
    jr c,invalid
db $fd,$73,40
db $fd,$72,41
db $fd,$75,42
db $fd,$74,43
db $fd,$6e,32
db $fd,$66,33
db $fd,$4e,24
db $fd,$46,25
    or a
    sbc hl,bc
db $fd,$6e,34
db $fd,$66,35
db $fd,$4e,26
db $fd,$46,27
    sbc hl,bc
    jr c,invalid
db $fd,$6e,28
db $fd,$66,29
db $fd,$4e,40
db $fd,$46,41
    or a
    sbc hl,bc
db $fd,$6e,30
db $fd,$66,31
db $fd,$4e,42
db $fd,$46,43
    sbc hl,bc
    jr c,invalid
push af
ld a,40
call context_hl
pop af
push af
ld a,24
call context_de
pop af
    ld bc,4
    ldir
    or a
    ret
invalid:
    scf
    ret

; Stream both halves of a 1024-byte index with the same sort/empty/found state.
; Save table LBA independently because scan_table may replace chosen_*.
scan_index:
db $fd,$6e,20
db $fd,$66,21
db $fd,$75,28
db $fd,$74,29
db $fd,$6e,22
db $fd,$66,23
db $fd,$75,30
db $fd,$74,31
db $fd,$6e,16
db $fd,$66,17
db $fd,$5e,18
db $fd,$56,19
db $fd,$75,51
db $fd,$74,52
db $fd,$73,53
db $fd,$72,54
    ld bc,2
    add hl,bc
    jr nc,table_no_carry
    inc de
table_no_carry:
db $fd,$75,24
db $fd,$74,25
db $fd,$73,26
db $fd,$72,27
db $fd,$6e,28
db $fd,$66,29
db $fd,$4e,24
db $fd,$46,25
    or a
    sbc hl,bc
db $fd,$6e,30
db $fd,$66,31
db $fd,$4e,26
db $fd,$46,27
    sbc hl,bc
    jr c,invalid
    xor a
db $fd,$77,47
db $fd,$77,48
db $fd,$6e,51
db $fd,$66,52
db $fd,$5e,53
db $fd,$56,54
    call ata_read
    ret c
    ld a,32
db $fd,$77,46
    call scan_sector
    ret c
db $fd,$6e,51
db $fd,$66,52
db $fd,$5e,53
db $fd,$56,54
    inc hl
    ld a,h
    or l
    jr nz,second
    inc de
second:
    call ata_read
    ret c
    ; Original markers: root 54 AA, child 54 52 54 AA.
db $fd,$6e,55
db $fd,$66,56
    ld de,510
    add hl,de
    ld a,(hl)
    cp $54
    jp nz,invalid
    inc hl
    ld a,(hl)
    cp $aa
    jp nz,invalid
db $fd,$7e,50
    or a
    jr z,tail_ok
    dec hl
    dec hl
    ld a,(hl)
    cp $52
    jp nz,invalid
    dec hl
    ld a,(hl)
    cp $54
    jp nz,invalid
tail_ok:
    ld a,31
db $fd,$77,46
    call scan_sector
    ret c
    jr found_one
ata_read:
db $fd,$4e,55
db $fd,$46,56
    db $dd,$e5,$fd,$e5 ; preserve guest frame and context
    push hl
    push de
db $fd,$6e,57
db $fd,$66,58
    push hl
    db $dd,$e1
db $fd,$6e,59
db $fd,$66,60
    push hl
    db $fd,$e1
    pop de
    pop hl
    ld a,4
    call $3d8e
    db $fd,$e1,$dd,$e1
    ret

save_unique:
db $fd,$7e,47
    or a
    jp nz,invalid
    inc a
db $fd,$77,47
push af
ld a,32
call context_hl
pop af
push af
ld a,16
call context_de
pop af
    ld bc,4
    ldir
push af
ld a,40
call context_hl
pop af
    ld c,4
    ldir
    or a
    ret
found_one:
db $fd,$7e,47
    or a
    jp z,invalid
    ret
next_record:
db $fd,$6e,44
db $fd,$66,45
    ld de,16
    add hl,de
db $fd,$75,44
db $fd,$74,45
    db $fd,$35,46
    ret
; Preserve AF in callers; helpers preserve BC and the non-result pair.
context_hl:
    push bc
    db $fd,$e5
    pop hl
    ld c,a
    ld b,0
    add hl,bc
    pop bc
    ret
context_de:
    push hl
    call context_hl
    ex de,hl
    pop hl
    ret
; Original MOA table is byte indexed (overlapping LE16 words).
; Input A=index, output HL=two adjacent bytes, preserves DE, clobbers BC.
crc_pair:
    srl a
    push af
    call crc_word
    pop af
    ret nc
    ld c,h
    push bc
    inc a
    call crc_word
    pop bc
    ld h,l
    ld l,c
    ret
; CRCword(n) from original polynomial $1021, input n; initial CRC=0.
; x = n XOR (n>>4); word = (x<<12) XOR (x<<5) XOR x.
crc_word:
    ld c,a
    rrca
    rrca
    rrca
    rrca
    and $0f
    xor c
    ld c,a
    rrca
    rrca
    rrca
    and $e0
    xor c
    ld l,a
    ld a,c
    rrca
    rrca
    rrca
    and $1f
    ld b,a
    ld a,c
    rlca
    rlca
    rlca
    rlca
    and $f0
    xor b
    ld h,a
    ret

module_end:
