org $5fb6
xor a
nop
; A=8 for data ready, 0 for command completion.
push bc
push de
ld e,a
in a,($f0)
in a,($f0)
in a,($f0)
in a,($f0)
ld bc,0
poll:
in a,($f0)
cp $ff
jr z,fail
bit 7,a
jr nz,again
bit 5,a
jr nz,fail
bit 0,a
jr nz,fail
and 8
cp e
jr z,ok
again:
dec bc
ld a,b
or c
jr nz,poll
fail:
ld a,7
scf
jr exit
ok:
or a
exit:
pop de
pop bc
ret
