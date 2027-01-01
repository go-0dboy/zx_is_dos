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
    jp c,check_code
    ld a,b
    cp $5c
    jp c,bad_arg
    jp nz,check_code
    ld a,c
    cp $c2
    jp c,bad_arg
check_code:
    push hl
    ld de,entry
    or a
    sbc hl,de
    pop hl
    jp c,check_stack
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
    jp nc,low_ok
    pop hl
    jp bad_arg
low_ok:
    ex de,hl
    pop hl
    or a
    sbc hl,de
    jp c,workspace_ok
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
    db $dd,$7e,5
    call sel_select
    jp c,done
    or a
    jp nz,done
db $fd,$75,12
db $fd,$74,13
db $fd,$73,14
db $fd,$72,15
db $fd,$6e,55
db $fd,$66,56
    ld de,22
    db $dd,$7e,5
    or a
    jp z,record_ready
record_loop:
    add hl,de
    dec a
    jp nz,record_loop
record_ready:
    ld de,10
    add hl,de
push hl
push af
push bc
db $fd,$e5
pop hl
ld bc,0
add hl,bc
pop bc
pop af
ex de,hl
pop hl
    ld bc,12
    ldir
    call validate_mount
    jp nc,valid
    ld a,6
    scf
    jp done
valid:
db $fd,$6e,12
db $fd,$66,13
db $fd,$5e,14
db $fd,$56,15
    xor a
    jp done
bad_arg:
    ld a,1
    scf
done:
    pop bc
    pop bc ; C = flags from LD A,R
    push af ; preserve status and carry
    bit 2,c
    jp z,return_di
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
    cp 4
    jp nc,sel_bad
    ld h,b
    ld l,c
    ld a,h
    cp $40
    jp c,sel_bad
    ld de,511
    add hl,de
    jp c,sel_bad
    push hl
    ld de,$5cbf
    or a
    sbc hl,de
    pop hl
    jp c,sel_guard_stack
    ld a,b
    cp $5c
    jp c,sel_bad
    jp nz,sel_guard_stack
    ld a,c
    cp $c2
    jp c,sel_bad
sel_guard_stack:
    ; Guard the entire workspace against the selector and nested transport.
    push hl
    db $dd,$e5
    pop hl
    ld de,128
    or a
    sbc hl,de
    ld a,h
    cp $40
    jp nc,sel_low_ok
    pop hl
    jp sel_bad
sel_low_ok:
    ex de,hl
    pop hl
    or a
    sbc hl,de
    jp c,sel_read_sector
    db $dd,$e5
    pop hl
    ld de,8
    add hl,de
    jp c,sel_bad
    or a
    sbc hl,bc
    jp nc,sel_bad
sel_read_sector:
    ld de,0
    ld hl,2
    ld a,2
    call $3d8e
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
    ld l,a
    ld h,0
    ld bc,crc_table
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
    jp nz,sel_crc_loop
    ld a,(hl)
    cp e
    jp nz,sel_invalid
    inc hl
    ld a,(hl)
    cp d
    jp nz,sel_invalid
    inc hl
    ld a,(hl)
    cp $55
    jp nz,sel_invalid
    inc hl
    ld a,(hl)
    cp $41
    jp nz,sel_invalid
    ; original 22-byte mount sel_record, same offsets as Lab02/Lab87.
    db $dd,$6e,0,$dd,$66,1
    ld de,22
    db $dd,$7e,3
    or a
    jp z,sel_record
sel_each:
    add hl,de
    dec a
    jp nz,sel_each
sel_record:
    ld a,(hl)
    or a
    jp nz,sel_mounted
    ld b,22
sel_empty:
    ld a,(hl)
    or a
    jp nz,sel_invalid
    inc hl
    djnz sel_empty
    ld a,4
    or a
    jp sel_done
sel_mounted:
    cp 1
    jp nz,sel_invalid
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
    jp nz,sel_invalid
    ld a,b
    or c
    or d
    or e
    jp z,sel_invalid
    inc hl
    ld a,(hl)
    cp $80
    jp nz,sel_invalid
    inc hl
    ld a,(hl)
    cp 1
    jp nz,sel_invalid
    inc hl
    ld a,(hl)
    cp 5
    jp nz,sel_invalid
    inc hl
    ld a,(hl)
    inc hl
    or (hl)
    jp nz,sel_invalid
    ; Result header LBA DE:HL, not authorization for any data read.
    ex de,hl
    ld d,b
    ld e,c
    xor a
    jp sel_done
sel_invalid:
    ld a,5
    scf
    jp sel_done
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
db $fd,$4e,55
db $fd,$46,56
    ld de,0
    ld hl,0
    ld a,3
    call $3d8e
    ret c
db $fd,$6e,55
db $fd,$66,56
push hl
push af
push bc
db $fd,$e5
pop hl
ld bc,28
add hl,bc
pop bc
pop af
ex de,hl
pop hl
    ld bc,4
    ldir
db $fd,$6e,28
db $fd,$66,29
db $fd,$5e,30
db $fd,$56,31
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
    jp z,mbr_flag
    cp $80
    jp nz,invalid
mbr_flag:
    ld de,4
    add hl,de
    ld a,(hl)
    or a
    jp z,mbr_next
db $fd,$77,49
    cp $53
    jp z,mbr_type
    cp $0b
    jp z,mbr_type
    cp $0c
    jp nz,invalid
mbr_type:
    ld de,4
    add hl,de
push hl
push af
push bc
db $fd,$e5
pop hl
ld bc,32
add hl,bc
pop bc
pop af
ex de,hl
pop hl
    ld bc,8
    ldir
    call verify_span
    ret c
db $fd,$7e,49
    cp $53
    jp nz,mbr_next
    call save_unique
    ret c
mbr_next:
    call next_record
    jp nz,mbr_loop
    call found_one
    ret c
    ; Root cannot cover service sectors 57/58.
db $fd,$6e,18
db $fd,$66,19
    ld a,h
    or l
    jp nz,root_service
db $fd,$6e,16
db $fd,$66,17
    ld de,56
    or a
    sbc hl,de
    jp c,root_service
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
    jp z,table_type
db $fd,$7e,50
    or a
    jp nz,invalid
db $fd,$7e,49
    cp 3
    jp z,table_type
    cp $83
    jp z,table_type
    cp 4
    jp nz,invalid
table_type:
    inc hl
push hl
push af
push bc
db $fd,$e5
pop hl
ld bc,32
add hl,bc
pop bc
pop af
ex de,hl
pop hl
    ld bc,4
    ldir
    inc hl
    ld c,4
    ldir
    call verify_span
    ret c
db $fd,$7e,49
    cp 4
    jp z,table_service_ok
db $fd,$6e,34
db $fd,$66,35
    ld a,h
    or l
    jp nz,table_service_ok
db $fd,$6e,32
db $fd,$66,33
    ld de,59
    or a
    sbc hl,de
    jp c,invalid
table_service_ok:
db $fd,$7e,50
    or a
    jp z,test_name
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
push hl
push af
push bc
db $fd,$e5
pop hl
ld bc,0
add hl,bc
pop bc
pop af
ex de,hl
pop hl
db $fd,$7e,50
    or a
    jp z,name_ready
push hl
push af
push bc
db $fd,$e5
pop hl
ld bc,6
add hl,bc
pop bc
pop af
ex de,hl
pop hl
name_ready:
    ld b,6
    call compare_bytes
    jp nz,table_next
db $fd,$7e,49
    cp 1
    jp nz,invalid
db $fd,$7e,50
    or a
    jp z,save_match
    ; Child must match both name and exact LBA from assignment.
push af
push bc
db $fd,$e5
pop hl
ld bc,32
add hl,bc
pop bc
pop af
push hl
push af
push bc
db $fd,$e5
pop hl
ld bc,12
add hl,bc
pop bc
pop af
ex de,hl
pop hl
    ld b,4
    call compare_bytes
    jp nz,invalid
save_match:
    call save_unique
    ret c
    jp table_next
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
    jp z,invalid
db $fd,$4e,32
db $fd,$46,33
    add hl,bc
    ex de,hl
db $fd,$4e,34
db $fd,$46,35
    adc hl,bc
    jp c,invalid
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
    jp c,invalid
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
    jp c,invalid
push af
push bc
db $fd,$e5
pop hl
ld bc,40
add hl,bc
pop bc
pop af
push hl
push af
push bc
db $fd,$e5
pop hl
ld bc,24
add hl,bc
pop bc
pop af
ex de,hl
pop hl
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
    jp nc,table_no_carry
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
    jp c,invalid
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
    jp nz,second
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
    jp z,tail_ok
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
    jp found_one
ata_read:
db $fd,$4e,55
db $fd,$46,56
    ld a,2
    jp $3d8e

save_unique:
db $fd,$7e,47
    or a
    jp nz,invalid
    inc a
db $fd,$77,47
push af
push bc
db $fd,$e5
pop hl
ld bc,32
add hl,bc
pop bc
pop af
push hl
push af
push bc
db $fd,$e5
pop hl
ld bc,16
add hl,bc
pop bc
pop af
ex de,hl
pop hl
    ld bc,4
    ldir
push af
push bc
db $fd,$e5
pop hl
ld bc,40
add hl,bc
pop bc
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
db 136,145
module_end:
