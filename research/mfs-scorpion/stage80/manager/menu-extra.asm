org extra_base
verify_prompt:
    ld a,3
    ld ($aa3d),a
    xor a
    ld ($ae24),a
    ld ($aa34),a
    jp $a89c
verify_result:
    ld sp,$b000
    xor a
    ld ($aa3d),a
    ld a,($4700)
    ld ($aa4f),a
    cp $a7
    jr z,repair_prompt
    call $8f29
    ld hl,check_text
    call $8f58
    ld a,($aa4f)
    call $8f8a
    call $a9dc
    jp $8c66
check_text:
    db 82,69,67,65,76,67,13,0
copy_text:
    db 49,45,52,32,81,0

repair_prompt:
    ld a,($4708)
    ld ($aa50),a
    call $8f29
    ld hl,repair_text
    call $8f58
repair_wait:
    call $a9dc
    cp 113
    jp z,$8c20
    cp 121
    jr nz,repair_wait
    ld a,3
    ld ($aa3d),a
    ld a,$59
    ld ($aa34),a
    jp $a89c
repair_text:
    db 82,69,67,65,76,67,13,77,66,82,32,102,108,97,103,32,109,105,115,109,97,116,99,104,13,82,101,112,97,105,114,63,32,89,47,81,0
