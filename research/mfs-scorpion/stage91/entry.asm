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
    ld (buf_ptr),bc
    ld de,0
    ld hl,0
    ld a,3
    call $3d8e
    jp c,done
    ld hl,(buf_ptr)
    ld de,capacity
    ld bc,4
    ldir
    ld bc,(buf_ptr)
    db $dd,$7e,5
    call sel_select
    jp c,done
    or a
    jp nz,done
    ld (mount_lba),hl
    ld (mount_lba+2),de
    ld hl,(buf_ptr)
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
    ld de,mount_names
    ld bc,12
    ldir
    call validate_mount
    jr nc,valid
    ld a,6
    scf
    jr done
valid:
    ld hl,(mount_lba)
    ld de,(mount_lba+2)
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
