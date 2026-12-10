; Runtime addresses of KAY loader after copy to RAM #5E00.
; All existing public entry points and geometry variables preserved.
; Multi-sector input: A = zero based sector, E = physical count,
; Carry = start at odd logical half. Caller saves BC.
org $5f06
push af
inc a
out ($70),a
ld a,e
out ($50),a
ld d,e
ld a,$21
out ($f0),a
pop af
jr nc,whole
call $5f43
ret c
ld b,$80
skip:
in a,($10)
djnz skip
call half
dec d
jr z,finished
whole:
call $5f43
ret c
call half
call half
dec d
jr nz,whole
finished:
jp $5fb6
half:
ld b,0
halfloop:
ld c,$10
ini
inc c
ini
jr nz,halfloop
ret
pad $5f43
; Old DRQ entry is kept.
ld a,8
jp $5fb8
pad $5f56
