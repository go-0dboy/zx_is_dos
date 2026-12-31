; Experimental direct VG93 read, A=logical track 0..159, HL=A000.
; Clobbers AF BC DE HL; preserves other registers. Carry=error, A=reason.
; 1=timeout, 2=status, 3=short transfer, 4=extra byte, 5=invalid track,
; 6=force interrupt could not reach idle. A=0 success.
; Poll budgets finite (DE counters), no ROM BIOS or system variables.
org $083f
fdd_read_track:
    call position_track
    ret c
    and 1
    ld a,$82
    jr z,sector_start
    ld a,$8a
    jr sector_start

; Identical seek/restore sequence for both directions. On success A=logical
; track, carry clear; on failure abort the controller before returning.
position_track:
    di
    cp 160
    jr nc,bad_track
    push af
    and 1
    ld a,$3c
    jr z,select_side
    ld a,$2c
select_side:
    out ($ff),a
    pop af
    push af
    or a
    jr nz,seek_cylinder
    ld a,$0b
    out ($1f),a
    call wait_irq
    jr c,seek_fail
    in a,($1f)
    and $9d
    cp 4
    jr nz,seek_status
    jr seek_done
seek_cylinder:
    srl a
    out ($7f),a
    ld a,$1b
    out ($1f),a
    call wait_irq
    jr c,seek_fail
    in a,($1f)
    and $99
    jr nz,seek_status
seek_done:
    pop af
    or a
    ret
seek_status:
    ld a,2
seek_fail:
sector_fail:
    pop bc
    jp abort_cmd
bad_track:
    ld a,5
    scf
    ret

; Both directions issue exactly the same original sector commands.
; Select transfer routine outside the per-byte polling loops.
sector_start:
    ld c,1
sector_loop:
    push af
    ld a,c
    out ($5f),a
    pop af
    push af
    out ($1f),a
    bit 5,a
    jr nz,send_sector
    call read_sector
    jr transfer_done
send_sector:
    call write_sector
transfer_done:
    jr c,sector_fail
    pop af
    inc c
    ld b,a
    ld a,c
    cp 17
    ld a,b
    jr nz,sector_loop
    xor a
    ret

; Shared wait budget covers all 256 bytes (not per byte).
read_sector:
    ld de,$ffff
    ld b,0
poll_byte:
    in a,($ff)
    bit 6,a
    jr nz,got_byte
    bit 7,a
    jr nz,short_sector
    dec de
    ld a,d
    or e
    jr nz,poll_byte
    jr timed_out
got_byte:
    in a,($7f)
    ld (hl),a
    inc hl
    djnz poll_byte
poll_end:
    in a,($ff)
    bit 6,a
    jr nz,long_sector
    bit 7,a
    jr nz,read_status
    dec de
    ld a,d
    or e
    jr nz,poll_end
    jr timed_out
read_status:
    in a,($1f)
    and $bf
    ret z
    ld a,2
    scf
    ret
short_sector:
    ld a,3
    scf
    ret
long_sector:
    ld a,4
    scf
    ret
timed_out:
    ld a,1
    scf
    ret
wait_irq:
    ld de,$ffff
wait_loop:
    in a,($ff)
    bit 7,a
    jr nz,irq_ok
    dec de
    ld a,d
    or e
    jr nz,wait_loop
    jr timed_out
irq_ok:
    xor a
    ret
abort_cmd:
    push af
    ld a,$d0
    out ($1f),a
    ld de,$ffff
abort_wait:
    in a,($1f)
    bit 0,a
    jr z,abort_ok
    dec de
    ld a,d
    or e
    jr nz,abort_wait
    pop af
    ld a,6
    scf
    ret
abort_ok:
    pop af
    scf
    ret

; Separate track writer: same drive A and physical geometry as reader.
; A=logical track, HL=A000; explicit confirmation is caller's responsibility.
; Carry failure, A=7 write protected. Never uses format/write-track command.
fdd_write_track:
    call position_track
    ret c
    push af
    in a,($1f)
    bit 6,a
    jr nz,w_protected
    pop af
    and 1
    ld a,$a2
    jp z,sector_start
    ld a,$aa
    jp sector_start
w_protected:
    pop bc
    ld a,7
    scf
    ret
write_sector:
    ld de,$ffff
    ld b,0
w_poll_byte:
    in a,($ff)
    bit 6,a
    jr nz,w_send
    bit 7,a
    jp nz,short_sector
    dec de
    ld a,d
    or e
    jr nz,w_poll_byte
    jp timed_out
w_send:
    ld a,(hl)
    out ($7f),a
    inc hl
    djnz w_poll_byte
w_end:
    in a,($ff)
    bit 6,a
    jp nz,long_sector
    bit 7,a
    jr nz,w_read_status
    dec de
    ld a,d
    or e
    jr nz,w_end
    jp timed_out
w_read_status:
    in a,($1f)
    or a
    ret z
    ld a,2
    scf
    ret

