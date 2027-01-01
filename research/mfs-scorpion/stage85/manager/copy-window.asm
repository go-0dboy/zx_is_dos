; RAM6. Browser child snapshot is for display only; native copy checks disk independently.
org $f400
    jp copy_arm
    jp direction_dispatch
    jp copy_after_draw
    jp copy_return
    jp copy_abort
copy_arm:
    ld a,1
    ld (copy_state),a
    ret
copy_abort:
    xor a
    ld (copy_state),a
    jp $8f29
direction_dispatch:
    ld a,(copy_state)
    or a
    jr nz,direction_window
    call $8f29
    jp $ab7c
direction_window:
    ld hl,$8800
    ld de,$f000
    ld bc,1024
    ldir
    xor a
    ld (copy_choice),a
direction_draw:
    ld hl,copy_descriptor
    call box
    ld hl,$0909
    call red_pos
    ld hl,copy_title
    call puts
    ld hl,$0a09
    ld a,(copy_choice)
    or a
    ld a,$32
    jr nz,first_attr
    ld a,$29
first_attr:
    call pos
    ld hl,import_text
    call puts
    ld hl,$0b09
    ld a,(copy_choice)
    or a
    ld a,$32
    jr z,second_attr
    ld a,$29
second_attr:
    call pos
    ld hl,export_text
    call puts
copy_release:
    ld bc,$00fe
    in a,(c)
    and 31
    cp 31
    jr nz,copy_release
copy_poll:
    ld bc,$fefe
    in a,(c)
    bit 0,a
    jr nz,copy_normal
    ld bc,$7ffe
    in a,(c)
    bit 0,a
    jp z,copy_cancel_local
    ld bc,$effe
    in a,(c)
    and $18
    cp $18
    jr z,copy_poll
    ld a,(copy_choice)
    xor 1
    ld (copy_choice),a
    jp direction_draw
copy_normal:
    ld bc,$fbfe
    in a,(c)
    bit 0,a
    jp z,copy_cancel_local
    ld bc,$bffe
    in a,(c)
    bit 0,a
    jr nz,copy_poll
    ld a,(copy_choice)
    jp $abae
copy_cancel_local:
    xor a
    ld (copy_state),a
    jp draw_entry
copy_return:
    ld a,(copy_state)
    or a
    jr nz,copy_return_window
    call $8f29
    jp $ac68
copy_return_window:
    ld a,($ace8)
    cp $a6
    ld a,3
    jr nz,return_draw
    ld a,2
return_draw:
    ld (copy_state),a
    ld hl,$f000
    ld de,$8800
    ld bc,1024
    ldir
    call build_map
    jp draw_entry
copy_after_draw:
    ld a,(copy_state)
    cp 2
    jr z,confirmation
    cp 3
    jr z,result
    jp $8dea
confirmation:
    ld hl,copy_confirm_descriptor
    call box
    ld hl,$0808
    call red_pos
    ld a,($ace6)
    or a
    ld hl,source_text
    jr z,confirm_media
    ld hl,target_text
confirm_media:
    call puts
    ld hl,$0908
    call red_pos
    ld hl,overwrite_text
    call puts
    ld hl,$0a0b
    call red_pos
    ld hl,confirm_title
    call puts
    ld hl,$0b0e
    call red_pos
    ld hl,yn_text
    call puts
copy_confirm:
    call edit_key
    cp 121
    jr z,copy_yes
    cp 110
    jr z,copy_exit
    cp 27
    jr z,copy_exit
    cp 113
    jr nz,copy_confirm
copy_exit:
    xor a
    ld (copy_state),a
    jp $8c20
copy_yes:
    ld a,1
    ld (copy_state),a
    ld a,$59
    ld ($ace7),a
    jp $abd5
result:
    ld hl,copy_result_descriptor
    call box
    ld hl,$0909
    call red_pos
    ld a,($ace8)
    cp $a5
    jr nz,result_error
    ld hl,done_text
    call puts
    jr result_prompt
result_error:
    ld hl,error_title
    call puts
    ld a,($ace8)
    ld b,a
    srl a
    srl a
    srl a
    srl a
    call hex_digit
    ld a,b
    and 15
    call hex_digit
result_prompt:
    ld hl,$0a09
    call red_pos
    ld hl,tracks_text
    call puts
    ld a,($ace9)
    ld l,a
    ld h,0
    call decimal
    ld hl,$0b09
    call red_pos
    ld hl,verified_text
    call puts
    ld hl,($acea)
    call decimal
    ld hl,$0c09
    call red_pos
    ld hl,error_exit
    call puts
copy_result_wait:
    call edit_key
    jp copy_exit
copy_confirm_descriptor:
    db 0,0,8,8,4,17,$32,15,$80,$32,6,23,32,0,17,12
copy_result_descriptor:
    db 0,0,9,9,4,14,$32,15,$80,$32,6,19,32,0,17,12
source_text:
    db 73,110,115,101,114,116,32,115,111,117,114,99,101,32,65,0
target_text:
    db 73,110,115,101,114,116,32,116,97,114,103,101,116,32,65,0
overwrite_text:
    db 79,118,101,114,119,114,105,116,101,115,32,100,105,115,107,0
tracks_text:
    db 84,114,97,99,107,115,58,32,0
verified_text:
    db 86,101,114,105,102,105,101,100,58,32,0
copy_descriptor:
    db 0,0,9,9,3,14,$32,15,$80,$32,6,19,32,0,17,12
copy_title:
    db 67,111,112,121,32,84,82,45,68,79,83,0
import_text:
    db 70,68,68,32,65,32,45,62,32,77,70,83,0
export_text:
    db 77,70,83,32,45,62,32,70,68,68,32,65,0
done_text:
    db 67,111,112,121,32,79,75,0
copy_choice:
    db 0
copy_state:
    db 0
