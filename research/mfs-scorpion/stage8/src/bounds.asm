; Experimental bounds policy for ide+6 0.5.4. Existing public wrappers unchanged.
; Source uses ordinary Z80 instructions; default profile is closed.
org $1465
guard_init:
    cp $fe
    jr z,init_keep
    ld (pending_device),a
    ld a,$ff
    ld (active_device),a
    ld a,(pending_device)
    push bc
    push de
    push hl
    call validate_profile
    pop hl
    pop de
    pop bc
    ret c
    ld a,(pending_device)
    call $102f
    ret c
    push af
    ld a,(pending_device)
    ld (active_device),a
    pop af
    ret

; Real iS-DOS sends A=FE after reads. Original INIT does not change
; the selected device for A>=8. Preserve this observed FE path only
; when an already-validated device remains selected.
init_keep:
    push bc
    push de
    push hl
    call validate_active
    pop hl
    pop de
    pop bc
    jr c,init_keep_fail
    ld a,$fe
    call $102f
    ret nc
init_keep_fail:
    push af
    ld a,$ff
    ld (active_device),a
    pop af
    ret

guard_read:
    call check_request
    ret c
    jp $1095
guard_write:
    call check_request
    ret c
    jp $10cb

; A=device 0..7, output HL=limit (exclusive), BC=encoded origin
; CY/A=7 rejects out-of-range device, unconfigured device or stale config.
; Main BC DE HL AF scratch; alternate registers, IX/IY unchanged.
validate_profile:
    cp 8
    jp nc,reject
    push af
    ld hl,($1010)
    ld de,(profile_hs)
    or a
    sbc hl,de
    jr nz,profile_bad_pop
    ld hl,($1022)
    ld de,(profile_bpc)
    or a
    sbc hl,de
    jr nz,profile_bad_pop
    pop af
    add a,a
    ld c,a
    ld b,0
    ld hl,$1012
    add hl,bc
    ld e,(hl)
    inc hl
    ld d,(hl)
    sla c
    ld hl,profile_devices
    add hl,bc
    ld c,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld a,d
    cp b
    jr nz,reject
    ld a,e
    cp c
    jr nz,reject
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld a,d
    or e
    jr z,reject
    ex de,hl
    ret
profile_bad_pop:
    pop af
reject:
    ld a,7
    scf
    ret

; The normal read/write wrappers reach the original kernel-return path.
; HL=buffer, DE=logical block, B=count. Reject before issuing ATA commands.
; Preserve BC DE HL, alternate regs, IX/IY; on success CY=0; on error A=7 CY=1.
check_request:
    push af
    push bc
    push de
    push hl
    call validate_active
    jr c,config_bad
    ld (checked_limit),hl
    pop hl
    pop de
    pop bc
    push bc
    push hl
    ld a,b
    or a
    jr z,count_bad
    ld h,0
    ld l,a
    add hl,de
    jr c,count_bad
    ld bc,(checked_limit)
    or a
    sbc hl,bc
    jr c,count_good
    jr z,count_good
count_bad:
    pop hl
    pop bc
    pop af
    jp reject
config_bad:
    pop hl
    pop de
    pop bc
    pop af
    jp reject
count_good:
    pop hl
    pop bc
    pop af
    or a
    ret

validate_active:
    ld a,(active_device)
    call validate_profile
    ret c
    ; Check selected physical offset and master/slave latch too.
    ld a,($1026)
    cp c
    jr nz,reject
    ld a,b
    and 7
    ld d,a
    ld a,($1027)
    cp d
    jr nz,reject
    ld a,b
    and $10
    or $a0
    ld d,a
    ld a,($1028)
    cp d
    jr nz,reject
    ret

; word: low=heads, high=sectors per track. word: logical blocks/cylinder.
profile_hs:
    dw 0
profile_bpc:
    dw 0
; 8 records: original encoded origin word, exclusive logical block limit word.
; zero limit disables device; trusted installer must validate MFS + geometry.
profile_devices:
    defs 32
pending_device:
    db 255
active_device:
    db 255
checked_limit:
    dw 0
