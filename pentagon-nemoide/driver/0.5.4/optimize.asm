; ide+6 optimized: preserve original ABI and CHS configuration.
; All public addresses and original half-sector stack writer remain unchanged.
; READ tail, replaces the old indefinite drain loop.
org $10b5
read_tail:
    call read_one_pos
    ret c
    call read_half
    call $12a7
    jp wait_end
pad $10c6
; skip original public WRITE wrapper at 10c6..10ca.
pad $10cb
write_native:
    call $126f
    ret c
    di
    ld a,b
    or a
    jr z,invalid
    dec a
    push hl
    ld l,a
    ld h,0
    add hl,de
    pop hl
    jr c,invalid
    call $1117
    jp c,write_tail
write_track:
    call $1160
    push bc
    call write_chunk
    pop bc
    ret c
    ld a,b
    or a
    jr z,write_last
    call $117f
    jr write_track
write_last:
    call $1172
    ret z
    jp write_tail
invalid:
    ld a,7
    scf
    ret
pad $1117
pad $111e
    call div_cyl
pad $1128
; Original head calculation and CHS programming retained.
pad $119f
read_chunk:
    push de
    push af
    inc a
    out ($70),a
    ld a,e
    out ($50),a
    ld a,$21
    out ($f0),a
    pop af
    jr nc,read_full
    call wait_drq
    jr c,read_exit
    call $12a7
    jr read_second
read_full:
    call wait_drq
    jr c,read_exit
    call read_half
read_second:
    call read_half
    dec e
    jr nz,read_full
    call wait_end
read_exit:
    pop de
    ret
; Shared bounded ATA wait. Preserve DE, HL. BC scratch as data transfers.
wait_drq:
    push de
    ld d,8
    jr poll_init
wait_end:
    push de
    ld d,0
poll_init:
    in a,($f0)
    in a,($f0)
    in a,($f0)
    in a,($f0)
    ld bc,0
poll:
    in a,($f0)
    bit 7,a
    jr nz,poll_next
    bit 5,a
    jr nz,poll_fail
    bit 0,a
    jr nz,poll_fail
    and 8
    cp d
    jr z,poll_ok
poll_next:
    dec bc
    ld a,b
    or c
    jr nz,poll
poll_fail:
    ld a,7
    scf
poll_ok:
    pop de
    ret
pad $11fd
write_chunk:
    push de
    inc a
    out ($70),a
    jr nc,write_full
    ld d,a
    call read_one
    jr c,write_exit
    push hl
    ld hl,$12e8
    call read_half
    call $12a7
    pop hl
    call wait_end
    jr c,write_exit
    ld a,d
    out ($70),a
    ld a,e
    call write_cmd
    jr c,write_exit
    push hl
    ld hl,$12e8
    call $12ba
    pop hl
    jr write_second
write_full:
    ld a,e
    call write_cmd
    jr c,write_exit
write_first:
    call $12ba
write_second:
    call $12ba
    dec e
    jr z,write_done
    call wait_drq
    jr nc,write_first
write_exit:
    pop de
    ret
write_done:
    call wait_end
    jr write_exit
; Shared ATA issue helpers. E holds zero-based physical sector for read_one_pos.
write_cmd:
    out ($50),a
    ld a,$31
    out ($f0),a
    jp wait_drq
read_one_pos:
    ld a,e
    inc a
    out ($70),a
read_one:
    ld a,1
    out ($50),a
    ld a,$21
    out ($f0),a
    jp wait_drq
saved_write:
    push hl
    ld hl,$12e8
    call $12ba
    pop hl
    ret
pad $126f
; Original kernel-call / BREAK routine 126F..129A retained.
pad $129b
; Fast half-sector transfer: 8 words per loop, 16 iterations.
read_half:
    jp fast_half
pad $12a7
pad $12ba
pad $13e8
fast_half:
    ld b,0
half_loop:
    ld c,$10
    ini
    inc c
    ini
    dec c
    ini
    inc c
    ini
    dec c
    ini
    inc c
    ini
    dec c
    ini
    inc c
    ini
    dec c
    ini
    inc c
    ini
    dec c
    ini
    inc c
    ini
    dec c
    ini
    inc c
    ini
    dec c
    ini
    inc c
    ini
    jr nz,half_loop
    ret
; Original discard entry 12A7 and stack write entry 12BA required by external code.

write_tail:
    call read_one_pos
    ret c
    call $12a7
    push hl
    ld hl,$12e8
    call read_half
    pop hl
    call wait_end
    ret c
    ld a,e
    inc a
    out ($70),a
    ld a,1
    call write_cmd
    ret c
    call $12ba
    call saved_write
    jp wait_end

; HL = logical block, DE = logical blocks per cylinder.
; Fast case for 16 heads * 32 sectors * 2 blocks = 1024.
; Fallback preserves original division semantics for other CHS geometries.
div_cyl:
    ld a,d
    cp 4
    jr nz,div_slow
    ld a,e
    or a
    jr nz,div_slow
    ld a,h
    srl a
    srl a
    ld c,a
    ld b,0
    ld a,h
    and 3
    ld h,a
    ret
div_slow:
    xor a
    ld b,a
    ld c,a
div_loop:
    sbc hl,de
    inc bc
    jr nc,div_loop
    dec bc
    add hl,de
    ret
