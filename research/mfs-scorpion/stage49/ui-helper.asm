org $ade6
clear_gap:
    xor a
    ld (ui_gap),a
    jp $8f29
pick_gap:
    cp 103
    jr nz,pick_normal
    ld a,1
    ld (ui_gap),a
    jp $a82d
pick_normal:
    cp 105
    jp z,$a82d
    jp $a813
invoke_gap:
    ld a,(ui_gap)
    ld ($4705),a
    or a
    jr z,invoke_done
    ld hl,$aa50
    ld de,$4718
    ld bc,8
    ldir
invoke_done:
    jp $4000
choose_confirmation:
    ld a,(ui_gap)
    or a
    ld hl,$aae4
    ret z
    ld hl,gap_warning
    ret
ui_gap:
    db 0
gap_warning:
    db 13,79,76,68,32,68,65,84,65,32,75,69,80,84,59,32,78,79,84,32,70,79,82,77,65,84,84,69,68,13,89,32,67,79,78,70,73,82,77,32,47,32,81,32,67,65,78,67,69,76,0
