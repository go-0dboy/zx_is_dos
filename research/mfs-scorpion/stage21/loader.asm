org $0600
    di
    ld sp,$5800
    ld hl,$0640
    ld de,$4800
    ld bc,1981
    ldir
    ld hl,$4fbd
    ld de,$4fbe
    ld bc,1535
    ld (hl),0
    ldir
    call $4808
after_scan:
    ld hl,$0dfd
    ld de,$4c20
    ld bc,1530
    ldir
    jp $4c20
