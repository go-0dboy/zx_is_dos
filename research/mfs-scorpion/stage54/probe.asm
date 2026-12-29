; Laboratory probe: read only, no ATA, original ROM1.
; $9000 result, $9001 mode (0 bounded forwarding, 1 native burst), $9002 length.
org $8000
di
ld sp,$bff0
xor a
ld ($9000),a
ld hl,0
ld ($9002),hl
ld a,($9001)
cp 2
jp z,direct_read
; Drive A and side 0, restore.
ld bc,$00ff
ld a,$3c
call port_out
ld bc,$001f
ld a,$0b
call port_out
call wait_irq
jp c,abort
ld bc,$001f
call port_in
and $9d
cp 4
jr nz,seek_error
ld bc,$005f
ld a,1
call port_out
ld bc,$001f
ld a,$82
call port_out
ld hl,$a000
ld a,($9001)
or a
jr nz,burst
; Fully bounded byte-by-byte forwarding through the original ROM.
ld de,$ffff
ld b,0
poll:
ld c,$ff
call port_in
bit 6,a
jr nz,got
bit 7,a
jr nz,short
dec de
ld a,d
or e
jr nz,poll
jr timeout
got:
ld c,$7f
call port_in
ld (hl),a
inc hl
djnz poll
poll_end:
ld c,$ff
call port_in
bit 6,a
jr nz,long
bit 7,a
jr nz,received
dec de
ld a,d
or e
jr nz,poll_end
jr timeout
burst:
; Native ROM entry: finite initial wait, not bounded mid-transfer.
; No production use: monitor and scratch region are limited by the host.
ld bc,$007f
ld de,0
call native_read
received:
ld de,$a000
or a
sbc hl,de
ld ($9002),hl
ld de,256
or a
sbc hl,de
jr nz,wrong_length
ld bc,$001f
call port_in
and $bf
jr nz,status_error
ld a,$a5
jr done
seek_error:
ld a,$e1
jr abort
timeout:
ld a,$e2
jr abort
short:
ld a,$e3
jr store_abort
long:
ld a,$e4
jr store_abort
wrong_length:
ld a,$e5
jr abort
status_error:
ld a,$e6
jr abort
store_abort:
push af
ld de,$a000
or a
sbc hl,de
ld ($9002),hl
pop af
abort:
push af
ld a,$d0
ld bc,$001f
call port_out
pop af
done:
ld ($9000),a
di
halt
jp done
wait_irq:
ld bc,$00ff
ld de,$ffff
wait_loop:
call port_in
bit 7,a
ret nz
dec de
ld a,d
or e
jr nz,wait_loop
ld a,$e2
scf
ret
; ROM1 activated by M1 at 3D2F; its RET transfers to native port primitive.
port_in:
push hl
ld hl,$3ff3
db $e3 ; EX (SP),HL
jp $3d2f
port_out:
push hl
ld hl,$3ff0
db $e3
jp $3d2f
native_read:
push hl
ld hl,$3fd5
db $e3
jp $3d2f

; Bounded Lab15 driver assembled into the exact native ROM512 candidate.
direct_read:
xor a
ld hl,$a000
call $3d88
push af
ld de,$a000
or a
sbc hl,de
ld ($9002),hl
pop af
jr c,direct_error
ld a,$a5
jp done
direct_error:
ld ($9004),a
ld a,$e7
jp done
