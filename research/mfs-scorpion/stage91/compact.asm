; Preserve AF in callers; helpers preserve BC and the non-result pair.
context_hl:
    push bc
    db $fd,$e5
    pop hl
    ld c,a
    ld b,0
    add hl,bc
    pop bc
    ret
context_de:
    push hl
    call context_hl
    ex de,hl
    pop hl
    ret
; Original MOA table is byte indexed (overlapping LE16 words).
; Input A=index, output HL=two adjacent bytes, preserves DE, clobbers BC.
crc_pair:
    srl a
    push af
    call crc_word
    pop af
    ret nc
    ld c,h
    push bc
    inc a
    call crc_word
    pop bc
    ld h,l
    ld l,c
    ret
; CRCword(n) from original polynomial $1021, input n; initial CRC=0.
; x = n XOR (n>>4); word = (x<<12) XOR (x<<5) XOR x.
crc_word:
    ld c,a
    rrca
    rrca
    rrca
    rrca
    and $0f
    xor c
    ld c,a
    rrca
    rrca
    rrca
    and $e0
    xor c
    ld l,a
    ld a,c
    rrca
    rrca
    rrca
    and $1f
    ld b,a
    ld a,c
    rlca
    rlca
    rlca
    rlca
    and $f0
    xor b
    ld h,a
    ret
