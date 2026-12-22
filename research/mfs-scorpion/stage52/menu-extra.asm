org $bf9b
verify_prompt:
    call $8f29
    ld hl,check_text
    call $8f58
    call $a9dc
    jp $8c66
check_text:
    db 82,69,67,65,76,67,32,79,70,70,13,75,69,89,32,82,69,76,79,65,68,0
copy_text:
    db 84,82,68,32,49,45,52,32,81,0
