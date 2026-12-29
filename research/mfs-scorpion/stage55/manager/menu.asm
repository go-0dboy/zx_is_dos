org menu_base
dispatch:
    dec a
    jp nz,$8df6
    ld a,($e800)
    or a
    jp z,$8c66
    dec a
    jr z,delete
    dec a
    jr z,copy_prompt
    jp verify_prompt
delete:
    call $ade6
    jp $a956
copy_prompt:
    call $8f29
    ld hl,copy_text
    call $8f58
copy_key:
    call $a9dc
    cp 113
    jp z,$8c20
    sub 49
    cp 4
    jr nc,copy_key
    ld e,a
    jp $8e8f
