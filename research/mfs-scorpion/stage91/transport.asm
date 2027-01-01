; Lab91 diagnostic raw transport ONLY (full sector option). No C=5/6 hook.
; A=half 0/1 (256 bytes), 2 (full 512 bytes), 3 (IDENTIFY capacity LE32 in destination), or 4 (private full sector, IX=cap low, IY=cap high, DI), DE:HL=LBA28, BC=destination.
; Return A=0 CY=0 or A=1 bad request /2 ATA /3 incompatible, CY=1.
; IX/IY and original IFF preserved. Main AF/BC/DE/HL smoke ABI clobbered.
; ProfROM uses #5CBF..#5CC1 for its RAM RST08 stub; target uses the same
; 3-byte space for IN/OUT (C),A and RET, saving/restoring all three bytes.
; Caller must own at least 96 bytes below its SP and not overwrite active caller stack.
org $0af7
entry:
    db $dd,$e5 ; push ix
    db $fd,$e5 ; push iy
    push af
    push de
    push hl
    push bc
    db $dd,$21,$00,$00 ; ld ix,0
    db $dd,$39 ; add ix,sp
    ; preflight: valid half, LBA28 and RAM destination.
    db $dd,$7e,7 ; ld a,(ix+7)
    cp 5
    jp nc,bad_request
    cp 4
    jr nz,mode_ok
    db $ed,$5f ; ld a,r
    db $ea ; jp pe,bad_request: require caller DI
    dw bad_request
mode_ok:
    db $dd,$7e,5 ; ld a,(ix+5)
    and $f0
    jp nz,bad_request
    ld h,b
    ld l,c
    ld a,h
    cp $40
    jp c,bad_request
    ld de,255
    db $dd,$7e,7
    cp 2
    jr z,length_full
    cp 4
    jr nz,length_ok
length_full:
    inc d
length_ok:
    add hl,de
    jp c,bad_request
    ; HL inclusive end. Exclude stub #5CBF..#5CC1.
    push hl
    ld de,$5cbf
    or a
    sbc hl,de
    pop hl
    jr c,check_stack
    ld a,b
    cp $5c
    jp c,bad_request
    jr nz,check_stack
    ld a,c
    cp $c2
    jp c,bad_request
check_stack:
    ; Conservative guard against collision with active frame +/-96 bytes.
    ; BC=start, HL=end. DE=frame address.
    push hl
    db $dd,$e5 ; push ix
    pop hl
    ld de,96
    or a
    sbc hl,de
    ld a,h
    cp $40
    jr nc,stack_low_ok
    pop hl
    jp bad_request
stack_low_ok:
    ex de,hl ; DE=lower frame limit
    pop hl
    or a
    sbc hl,de
    jr c,check_stub_stack
    db $dd,$e5 ; push ix
    pop hl
    ld de,14
    add hl,de
    jp c,bad_request
    or a
    sbc hl,bc
    jp nc,bad_request
check_stub_stack:
    ; Also reject stack frame crossing the 3-byte trampoline.
    db $dd,$e5
    pop hl
    ld de,14
    add hl,de
    jp c,bad_request
    ld de,$5cbf
    or a
    sbc hl,de
    jr c,prepare
    db $dd,$e5
    pop hl
    ld de,96
    or a
    sbc hl,de
    ld de,$5cc2
    or a
    sbc hl,de
    jp c,bad_request
prepare:
    ; Match ProfROM's LD A,R / saved P/V mechanism. DI before stub mutations.
    db $ed,$5f ; ld a,r
    push af
    di
    ld a,($5cc1)
    push af
    ld hl,($5cbf)
    push hl
    ld hl,$78ed
    ld ($5cbf),hl
    ld a,$c9
    ld ($5cc1),a
    ; Mode 4 is private, within a caller-owned validated DI transaction.
    db $dd,$7e,7
    cp 4
    jr nz,fresh_identify
    db $dd,$6e,10,$dd,$66,11 ; original IX: capacity low
    db $dd,$5e,8,$dd,$56,9 ; original IY: capacity high
    call check_cap
    or a
    jp nz,finish
    jr read_request
fresh_identify:
    ; First IDENTIFY: no READ LBA is issued until profile and capacity validated.
    call identify
    jp c,ata_error
    ; IDENTIFY returns capacity DE:HL; CY signals transport failure.
    ; carry indicates transport error; A=0 valid, A=3 incompatible
    or a
    jp nz,finish
    db $dd,$7e,7
    cp 3
    jr nz,read_request
    db $dd,$4e,0,$dd,$46,1
    ld a,l
    db $02 ; ld (bc),a
    inc bc
    ld a,h
    db $02
    inc bc
    ld a,e
    db $02
    inc bc
    ld a,d
    db $02
    xor a
    jp finish
read_request:
    ; compare capacity DE:HL > requested LBA from stack frame
    db $dd,$4e,2 ; ld c,(ix+2)
    db $dd,$46,3 ; ld b,(ix+3)
    or a
    sbc hl,bc
    push hl
    ex de,hl
    db $dd,$4e,4
    db $dd,$46,5
    sbc hl,bc
    pop de
    jr c,profile_error
    ld a,h
    or l
    or d
    or e
    jr z,profile_error
    ; Wait while bus idle before changing head register.
    call wait_idle
    jp c,ata_error
    db $dd,$7e,5
    or $e0
    ld bc,$80d0
    call port_out
    call settle
    call wait_idle
    jp c,ata_error
    ld bc,$8050
    ld a,1
    call port_out
    ld bc,$8070
    db $dd,$7e,2
    call port_out
    ld bc,$8090
    db $dd,$7e,3
    call port_out
    ld bc,$80b0
    db $dd,$7e,4
    call port_out
    ld a,$20
    call issue
    jp c,ata_error
    db $dd,$6e,0 ; ld l,(ix+0)
    db $dd,$66,1 ; ld h,(ix+1)
    db $dd,$7e,7
    cp 2
    jr z,full_sector
    cp 4
    jr z,full_sector
    or a
    jr nz,odd_half
    call copy_half
    call skip_half
    jr completed
odd_half:
    call skip_half
    call copy_half
    jr completed
full_sector:
    call copy_half
    call copy_half
completed:
    call wait_complete
    jp c,ata_error
    xor a
    jr finish
profile_error:
    ld a,3
    jr finish
ata_error:
    ld a,2
finish:
    ld e,a
    pop hl
    ld ($5cbf),hl
    pop af
    ld ($5cc1),a
    pop af
    ld d,0
    db $e2 ; jp po,interrupt_flag
    dw interrupt_flag
    inc d
interrupt_flag:
    jr restore_frame
bad_request:
    ld e,1
    ld d,0 ; leave IFF unchanged (no DI executed)
restore_frame:
    ld hl,8
    add hl,sp
    db $f9 ; ld sp,hl
    db $fd,$e1 ; pop iy
    db $dd,$e1 ; pop ix
    ld a,e
    or a
    jr z,return_flag
    scf
return_flag:
    bit 0,d
    ret z
    ei
    ret

; IDENTIFY via the original 3-byte-stub pattern: retain only required words in
; registers / stack, no 512-byte temporary buffer. Master LBA28, 512-byte profile.
identify:
    call wait_idle
    ret c
    ld a,$e0
    ld bc,$80d0
    call port_out
    call settle
    call wait_idle
    ret c
    ld a,$ec
    call issue
    ret c
    ld de,0 ; D=profile flags, E=word index
id_loop:
    ld bc,$8010
    call port_in
    ld l,a
    inc c
    call port_in
    ld h,a
    ld a,e
    cp 49
    jr nz,id_60
    bit 1,h
    jr z,id_next
    inc d
    jr id_next
id_60:
    cp 60
    jr nz,id_61
    push hl
    jr id_next
id_61:
    cp 61
    jr nz,id_106
    push hl
    jr id_next
id_106:
    cp 106
    jr nz,id_next
    ld a,h
    and $d0
    cp $50
    jr nz,id_next
    inc d
    inc d
id_next:
    inc e
    jr nz,id_loop
    ld a,d
    push af
    call wait_complete
    jr c,id_completion_error
    pop af
    pop de
    pop hl
    cp 1
    jr nz,id_incompatible
check_cap:
    ld a,d
    cp $10
    jr c,id_nonzero
    jr nz,id_incompatible
    ld a,e
    or h
    or l
    jr nz,id_incompatible
id_nonzero:
    ld a,d
    or e
    or h
    or l
    jr z,id_incompatible
    xor a
    ret
id_completion_error:
    pop af
    pop de
    pop hl
    scf
    ret
id_incompatible:
    ld a,3
    or a
    ret

copy_half:
    ld d,128
    ld bc,$8010
copy_word:
    call port_in
    ld (hl),a
    inc hl
    inc c
    call port_in
    ld (hl),a
    inc hl
    dec c
    dec d
    jr nz,copy_word
    ret
skip_half:
    ld d,128
    ld bc,$8010
skip_word:
    call port_in
    inc c
    call port_in
    dec c
    dec d
    jr nz,skip_word
    ret
issue:
    ld bc,$80f0
    call port_out
    call settle
    ld de,0
wait_drq:
    call port_in
    cp $ff
    jr z,bad_status
    bit 7,a
    jr nz,wait_data_next
    and $29
    cp $08
    jr z,good_status
    or a
    jr nz,bad_status
wait_data_next:
    dec de
    ld a,d
    or e
    jr nz,wait_drq
    jr bad_status
settle:
    ld bc,$80f0
    call port_in
    call port_in
    call port_in
    jp port_in
wait_idle:
    ld bc,$80f0
    ld de,0
idle_loop:
    call port_in
    cp $ff
    jr z,bad_status
    bit 7,a
    jr nz,idle_next
    bit 3,a
    jr nz,bad_status
    bit 6,a
    jr nz,good_status
idle_next:
    dec de
    ld a,d
    or e
    jr nz,idle_loop
    jr bad_status
wait_complete:
    ld bc,$80f0
    ld de,0
complete_loop:
    call port_in
    cp $ff
    jr z,bad_status
    bit 7,a
    jr nz,complete_next
    and $69
    cp $40
    jr nz,bad_status
good_status:
    or a
    ret
complete_next:
    dec de
    ld a,d
    or e
    jr nz,complete_loop
bad_status:
    scf
    ret

port_in:
    push af
    ld a,$78
    jr port_gate
port_out:
    push af
    ld a,$79
port_gate:
    ld ($5cc0),a
    pop af
    ; Return address must be in #3Dxx to remap TR-DOS on M1.
    push hl
    ld hl,$3d30
    db $e3 ; ex (sp),hl
    jp $5cbf
