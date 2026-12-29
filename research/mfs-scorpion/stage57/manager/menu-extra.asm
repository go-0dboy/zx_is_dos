org extra_base
verify_prompt:
    ld a,3
    ld ($aa3d),a
    xor a
    ld ($ae24),a
    jp $a89c
verify_result:
    ld sp,$b000
    xor a
    ld ($aa3d),a
    ld a,($4700)
    ld ($aa4f),a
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
