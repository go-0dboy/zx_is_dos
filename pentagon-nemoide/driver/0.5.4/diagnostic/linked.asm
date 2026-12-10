; NemoIDE diagnostic 0.3.2 read-only probe -- candidate patched iS-DOS read + direct ATA.
; Fixed jump table for emulator regression; normal entry 8000.
; Memory: program 8000-AFFF, driver B000-B3E7; buffers C000-DFFF.
org $8000
    jp start
    jp probe_direct
    jp probe_chs
    jp probe_one
    jp probe_two
    jp probe_three
    jp probe_odd
start:
    ld a,2
    call $1601
    xor a
    ld (locked),a
    call drawmenu
menu:
    call key
    cp 6
    jp z,exitui
    ld b,a
    ld a,(locked)
    or a
    jp nz,menu
    ld a,b
    cp 0
    jp z,showmenu
    cp 17
    jp z,menu
    ld (choice),a
    push af
    xor a
    ld (split_mode),a
    pop af
    cp 15
    jp z,menuatawrite
    cp 16
    jp z,menudriverwrite
    cp 12
    jp z,menurepro
    cp 13
    jp z,menusplit
    cp 14
    jp z,menusplitoffset
    cp 1
    jp z,menudirect
    cp 2
    jp z,menuchsp
    cp 3
    jp z,menuone
    cp 4
    jp z,menutwo
    cp 5
    jp z,menuthree
    cp 8
    jp z,menumatrix
    cp 9
    jp z,menuscan
    cp 10
    jp z,menudrvscan
    cp 11
    jp z,menuoffset
    ld hl,name7
    call prepare
    call probe_odd
    jp menuresult
showmenu:
    call drawmenu
    jp menu
exitui:
    call $0daf
    ret
menudirect:
    ld hl,name1
    call prepare
    call probe_direct
    jp menuresult
menuchsp:
    ld hl,name2
    call prepare
    call probe_chs
    jp menuresult
menuone:
    ld hl,name3
    call prepare
    call probe_one
    jp menuresult
menutwo:
    ld hl,name4
    call prepare
    call probe_two
    jp menuresult
menuthree:
    ld hl,name5
    call prepare
    call probe_three
    jp menuresult
menumatrix:
    ld hl,name8
    call prepare
    call matrix
    jp menuresult
menuscan:
    ld hl,name9
    call prepare
    call fullscan
    jp menuresult
menudrvscan:
    ld hl,namea
    call prepare
    call driverfullscan
    jp menuresult
menurepro:
    ld hl,namec
    call prepare
    call reproduce
    jp menuresult
menusplit:
    ld hl,named
    call prepare
    ld a,1
    ld (split_mode),a
    call matrix
    jp menuresult
menusplitoffset:
    ld hl,namee
    call prepare
    ld a,1
    ld (split_mode),a
    call offsettest
    jp menuresult
menuatawrite:
    ld hl,namef
    call prepare
    call confirmwrite
    jp c,menuresult
    call directwrite
    jp menuresult
menudriverwrite:
    ld hl,nameg
    call prepare
    call confirmwrite
    jp c,menuresult
    call driverwrite
    jp menuresult
confirmwrite:
    ld hl,writewarning
    call puts
    call key
    cp 17
    jp nz,aborttest
    ; redraw after confirmation; never leave warning on result
    ld a,(choice)
    cp 15
    ld hl,namef
    jp z,confirmredraw
    ld hl,nameg
confirmredraw:
    call prepare
    or a
    ret
menuoffset:
    ld hl,nameb
    call prepare
    call offsettest
menuresult:
    jp c,menufail
    ld a,22
    call atrow
    ld a,24
    ld (limitrow),a
    ld a,22
    ld b,$44
    call rowcolor
    ld hl,passmsg
    call puts
    jp menu
menufail:
    ld a,(stage)
    cp $fd
    jp z,menuabort
    ld a,16
    call atrow
    ld a,22
    ld (limitrow),a
    ld a,16
    ld b,$42
    call rowcolor
    call fail
    ld a,22
    call atrow
    ld a,24
    ld (limitrow),a
    ld a,22
    ld b,$42
    call rowcolor
    ld a,(locked)
    or a
    jp nz,lockscreen
    ld a,(status)
    cp $ff
    jp z,normalfail
    and $88
    jp z,normalfail
lockscreen:
    ld a,1
    ld (locked),a
    ld hl,lockedmsg
    ld a,(stage)
    cp $37
    jp nz,lockprint
    ld hl,dangermsg
lockprint:
    call puts
    ld a,23
    call atrow
    ld hl,exitonlymsg
    call puts
    jp menu
menuabort:
    ld a,22
    call atrow
    ld a,24
    ld (limitrow),a
    ld a,22
    ld b,$46
    call rowcolor
    ld hl,abortedmsg
    call puts
    jp menu
normalfail:
    ld hl,failedmsg
    call puts
    jp menu
; screen UI: full redraw only at test selection; details remain until key.
drawmenu:
    call screeninit
    ld hl,menuui
    call puts
    ld a,23
    call atrow
    ld hl,menuftr
    jp puts
prepare:
    push hl
    call screeninit
    pop hl
    ld a,1
    call atrow
    ld a,1
    ld b,$45
    call rowcolor
    call puts
    ld a,22
    call atrow
    ld hl,runningmsg
    call puts
    ld a,23
    call atrow
    ld hl,testftr
    call puts
    ld a,16
    ld (limitrow),a
    ld a,3
    call atrow
    ret
screeninit:
    ld hl,$4000
    ld de,$4001
    ld bc,6143
    ld (hl),0
    ldir
    ld hl,$5800
    ld de,$5801
    ld bc,767
    ld (hl),$47
    ldir
    xor a
    ld (uicol),a
    ld (uirow),a
    ld a,24
    ld (limitrow),a
    xor a
    ld b,$4f
    call rowcolor
    ld a,23
    ld b,$4f
    call rowcolor
    ld hl,titlemsg
    jp puts
; A=row, B=attribute. Row buffer and cursor independent of ROM.
rowcolor:
    push af
    push bc
    push de
    push hl
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld de,$5800
    add hl,de
    ld a,b
    ld b,32
rowcolorloop:
    ld (hl),a
    inc hl
    djnz rowcolorloop
    pop hl
    pop de
    pop bc
    pop af
    ret
atrow:
    ld (uirow),a
    xor a
    ld (uicol),a
    ret
; Write one glyph straight to Spectrum bitmap. Never scroll or invoke ROM PRINT.
; All input registers/flags preserved. Font comes from BASIC CHARS variable.
putchar:
    push af
    push bc
    push de
    push hl
    cp 13
    jp z,uinewline
    ld c,a
    ld a,(uicol)
    cp 32
    jp c,uipos
    xor a
    ld (uicol),a
    ld a,(uirow)
    inc a
    ld (uirow),a
uipos:
    ld a,(limitrow)
    ld b,a
    ld a,(uirow)
    cp b
    jp nc,uireturn
    and 7
    rlca
    rlca
    rlca
    rlca
    rlca
    ld b,a
    ld a,(uicol)
    or b
    ld e,a
    ld a,(uirow)
    and 24
    or $40
    ld d,a
    ld l,c
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    ld bc,($5c36)
    add hl,bc
    ld b,8
uiglyph:
    ld a,(hl)
    ld (de),a
    inc hl
    inc d
    djnz uiglyph
    ld a,(uicol)
    inc a
    ld (uicol),a
    jp uireturn
uinewline:
    xor a
    ld (uicol),a
    ld a,(uirow)
    inc a
    ld (uirow),a
uireturn:
    pop hl
    pop de
    pop bc
    pop af
    ret
uirow:
    db 0
uicol:
    db 0
limitrow:
    db 24
locked:
    db 0
name1:
    db 49,32,32,65,84,65,32,76,66,65,32,47,32,73,68,69,78,84,73,70,89,0
name2:
    db 50,32,32,67,72,83,32,70,73,88,69,68,32,47,32,73,78,73,0
name3:
    db 51,32,32,73,83,45,68,79,83,32,66,76,79,67,75,32,48,32,40,49,41,0
name4:
    db 52,32,32,73,83,45,68,79,83,32,66,76,79,67,75,83,32,48,45,49,32,40,50,41,0
name5:
    db 53,32,32,73,83,45,68,79,83,32,66,76,79,67,75,83,32,48,45,50,32,40,51,41,0
name7:
    db 55,32,32,73,83,45,68,79,83,32,66,76,79,67,75,32,49,32,40,79,68,68,41,0
menuui:
    db 13,32,49,32,65,84,65,32,76,66,65,32,47,32,73,68,69,78,84,73,70,89,13,32,50,32,67,72,83,32,102,105,120,101,100,32,47,32,73,78,73,13,32,51,32,105,83,45,68,79,83,32,98,108,111,99,107,32,48,13,32,52,32,105,83,45,68,79,83,32,98,108,111,99,107,115,32,48,45,49,13,32,53,32,105,83,45,68,79,83,32,98,108,111,99,107,115,32,48,45,50,13,32,55,32,105,83,45,68,79,83,32,111,100,100,32,98,108,111,99,107,32,49,13,32,56,32,82,69,65,68,32,109,97,116,114,105,120,32,32,66,32,99,121,108,105,110,100,101,114,13,32,67,32,82,69,65,68,32,111,100,100,32,49,32,99,111,117,110,116,32,51,13,32,68,32,115,112,108,105,116,32,109,97,116,114,105,120,32,69,32,115,112,108,105,116,32,99,121,108,13,32,57,32,65,84,65,32,102,117,108,108,32,32,32,32,65,32,105,83,45,68,79,83,32,102,117,108,108,13,32,83,80,65,67,69,32,115,116,111,112,115,32,115,99,97,110,13,13,32,70,32,65,84,65,32,87,82,73,84,69,32,40,115,112,97,114,101,32,67,70,41,13,32,71,32,105,83,45,68,79,83,32,87,82,73,84,69,32,40,115,112,97,114,101,32,67,70,41,13,13,32,54,32,69,120,105,116,32,116,111,32,66,65,83,73,67,13,0
menuftr:
    db 32,83,101,108,101,99,116,32,116,101,115,116,32,47,32,54,32,69,88,73,84,0
testftr:
    db 48,32,77,69,78,85,32,32,49,45,53,44,55,45,57,44,65,45,71,32,84,69,83,84,32,32,54,32,69,88,73,84,0
runningmsg:
    db 82,85,78,78,73,78,71,46,46,46,32,32,32,32,32,32,32,32,32,32,32,32,32,32,32,32,32,32,32,32,32,32,0
failedmsg:
    db 70,65,73,76,32,45,32,105,110,115,112,101,99,116,32,100,101,116,97,105,108,115,32,32,32,32,32,32,32,32,32,32,0
lockedmsg:
    db 80,79,87,69,82,32,79,70,70,32,67,79,77,80,85,84,69,82,32,65,78,68,32,72,68,68,32,32,32,32,32,32,0
exitonlymsg:
    db 54,32,69,88,73,84,32,45,32,111,116,104,101,114,32,116,101,115,116,115,32,108,111,99,107,101,100,32,32,32,32,32,0
; Independent tests: never issue a command if previous DRQ is set.
probe_direct:
    call directread
    ret c
    call geometry
    or a
    ret
probe_chs:
    call preflight
    ret c
    call geometry
    call setzero
    ld a,1
    ld (count),a
    ld a,$20
    ld hl,$c200
    call transfer
    ret c
    ld hl,chsfixmsg
    call puts
    ld a,1
    ld (chsprobe),a
    ld a,$21
    ld hl,$c400
    call transfer
    ret c
    ld hl,$c200
    ld de,$c400
    ld bc,512
    call compare
    ret c
    ld hl,chsvarmsg
    call puts
    ld a,1
    ld (iniprobe),a
    ld a,$21
    ld hl,$c400
    call transfer
    ret c
    ld hl,$c200
    ld de,$c400
    ld bc,512
    jp compare
probe_one:
    ld hl,0
    ld a,1
    jp probe_driver
probe_two:
    ld hl,0
    ld a,2
    jp probe_driver
probe_three:
    ld hl,0
    ld a,3
    jp probe_driver
probe_odd:
    ld hl,1
    ld a,1
probe_driver:
    ld (block),hl
    ld (probe_n),a
    call preflight
    ret c
    call geometry
    ld hl,initmsg
    call puts
    call driverinit
    push af
    call drvreport
    pop af
    ret c
    ld a,(status)
    and $a9
    jp nz,drvprotocol
    call setzero
    ld a,2
    ld (count),a
    ld a,$20
    ld hl,$c200
    call transfer
    ret c
    ; prefill destination to expose short transfers.
    ld hl,$c600
    ld de,$c601
    ld bc,1023
    ld (hl),$a5
    ldir
    ld hl,probemsg
    call puts
    ld hl,(block)
    call hexword
    ld a,32
    call putchar
    ld a,(probe_n)
    call hex
    call newline
    ld a,$32
    ld (stage),a
    ld a,(probe_n)
    ld b,a
    ld c,0
    ld hl,$c600
    ld de,(block)
    call drvread
    push af
    call drvreport
    pop af
    ret c
    ld hl,comparemsg
    call puts
    ld hl,$c200
    ld a,(block)
    bit 0,a
    jp z,probecmp
    ld hl,$c300
probecmp:
    ld a,(probe_n)
    ld b,a
    ld c,0
    ld de,$c600
    call compare
    ret c
    ld a,(status)
    and $a9
    jp nz,drvprotocol
    or a
    ret
drvprotocol:
    ld a,$33
    ld (stage),a
    scf
    ret
; report raw return AF captured before any ROM output.
drvreport:
    ld hl,drvretmsg
    call puts
    ld a,(drivercode)
    call hex
    ld a,32
    call putchar
    ld a,(drvflags)
    call hex
    ld a,32
    call putchar
    ld a,(status)
    call hex
    ld a,32
    call putchar
    ld a,(errorreg)
    call hex
    call newline
    ret
geometry:
    ld hl,geommsg
    call puts
    ld hl,($c002)
    call hexword
    ld a,32
    call putchar
    ld hl,($c006)
    call hexword
    ld a,32
    call putchar
    ld hl,($c00c)
    call hexword
    call newline
    ld hl,rawmsg
    call puts
    ld hl,($c07a)
    call hexword
    ld hl,($c078)
    call hexword
    call newline
    ld hl,modelmsg
    call puts
    ld hl,$c036
    ld b,20
modelnext:
    inc hl
    ld a,(hl)
    dec hl
    call modelchar
    ld a,(hl)
    call modelchar
    inc hl
    inc hl
    djnz modelnext
    call newline
    ret
modelchar:
    cp 32
    jp c,modelbad
    cp 127
    jp c,modelprint
modelbad:
    ld a,46
modelprint:
    push bc
    push hl
    call putchar
    pop hl
    pop bc
    ret
; Read-only hardware preflight. ATA taskfile register readback, diagnostic,
; IDENTIFY, geometry, capacity. All transfers through direct port I/O.
preflight:
    call setzero
    xor a
    ld (stage),a
    ld (errorreg),a
    ld (status),a
    ld (drivercode),a
    ld (chsprobe),a
    ld (iniprobe),a
    ld (drvflags),a
    ld (base_lo),a
    ld (base_lo+1),a
    ld (base_hi),a
    ld (base_hi+1),a
    ld hl,ctrlmsg
    call puts
    di
    ld bc,$80d0
    ld a,$e0
    out (c),a
    ld bc,$80f0
    call settle
    call waitidle
    jp c,atafail
    ld a,1
    ld (stage),a
    ld bc,$8050
    ld a,$55
    out (c),a
    in a,(c)
    cp $55
    jp nz,atafail
    ld a,$aa
    out (c),a
    in a,(c)
    cp $aa
    jp nz,atafail
    ld bc,$8070
    ld a,$a5
    out (c),a
    in a,(c)
    cp $a5
    jp nz,atafail
    ld bc,$8090
    ld a,$5a
    out (c),a
    in a,(c)
    cp $5a
    jp nz,atafail
    ld bc,$80b0
    ld a,$c3
    out (c),a
    in a,(c)
    cp $c3
    jp nz,atafail
    ld bc,$80f0
    ld a,$90
    out (c),a
    call settle
    call waitend
    jp c,atafail
    ld bc,$8030
    in a,(c)
    ld (errorreg),a
    cp 1
    jp nz,atafail
    ei
    ld hl,identmsg
    call puts
    call setzero
    ld a,1
    ld (count),a
    ld a,$ec
    ld hl,$c000
    call transfer
    ret c
    ld a,($c063)
    bit 1,a
    jp z,unsupported
    ld hl,($c078)
    ld (caplo),hl
    ld hl,($c07a)
    ld (caphi),hl
    ld de,(caplo)
    ld a,h
    or l
    or d
    or e
    jp nz,capready
    ; Xpeccy and some legacy drives omit LBA total: use CHS estimate.
    ld hl,chsmsg
    call puts
    ld hl,($c006)
    ld a,h
    or a
    jp nz,unsupported
    ld a,l
    or a
    jp z,unsupported
    ld b,a
    ld de,($c00c)
    ld a,d
    or a
    jp nz,unsupported
    ld a,e
    or a
    jp z,unsupported
    ld hl,0
mulheads:
    add hl,de
    djnz mulheads
    ld (spc),hl
    ld de,($c002)
    ld a,d
    or e
    jp z,unsupported
    ld hl,0
    ld (caplo),hl
    ld (caphi),hl
mulcyl:
    push de
    ld hl,(caplo)
    ld de,(spc)
    add hl,de
    ld (caplo),hl
    ld hl,(caphi)
    ld de,0
    adc hl,de
    ld (caphi),hl
    pop de
    dec de
    ld a,d
    or e
    jp nz,mulcyl
capready:
    ld hl,(caphi)
    ld a,h
    and $f0
    jp nz,unsupported
    ld a,h
    or l
    jp nz,capok
    ld hl,(caplo)
    ld de,4
    or a
    sbc hl,de
    jp c,unsupported
capok:
    ld hl,capmsg
    call puts
    ld hl,(caphi)
    call hexword
    ld hl,(caplo)
    call hexword
    call newline
    or a
    ret
unsupported:
    ld a,$fe
    ld (stage),a
    scf
    ret
setzero:
    ld hl,0
    ld (lbalo),hl
    ld (lbahi),hl
    ret
; True iff current LBA < capacity.
inrange:
    ld hl,(lbahi)
    ld de,(caphi)
    or a
    sbc hl,de
    ret c
    jp nz,outofrange
    ld hl,(lbalo)
    ld de,(caplo)
    or a
    sbc hl,de
    ret
outofrange:
    or a
    ret
inclba:
    ld hl,(lbalo)
    inc hl
    ld (lbalo),hl
    ld a,h
    or l
    ret nz
    ld hl,(lbahi)
    inc hl
    ld (lbahi),hl
    ret
; Read twice and compare each 512-byte sector. Tests multiple LBA boundaries.
directread:
    call preflight
    ret c
    ld hl,readmsg
    call puts
    ld hl,samples
    ld (sampleptr),hl
    ld a,8
    ld (samplesleft),a
samplesloop:
    ld hl,(sampleptr)
    ld e,(hl)
    inc hl
    ld d,(hl)
    inc hl
    ld (lbalo),de
    ld e,(hl)
    inc hl
    ld d,(hl)
    inc hl
    ld (lbahi),de
    ld (sampleptr),hl
    call inrange
    jp nc,samplesnext
    call readpair
    ret c
samplesnext:
    ld a,(samplesleft)
    dec a
    ld (samplesleft),a
    jp nz,samplesloop
    ; final address = capacity - 1
    ld hl,(caplo)
    ld de,1
    or a
    sbc hl,de
    ld (lbalo),hl
    ld hl,(caphi)
    ld de,0
    sbc hl,de
    ld (lbahi),hl
    call readpair
    ret c
    ; Multi-sector PIO and independent single sector comparison.
    call setzero
    ld hl,multimsg
    call puts
    ld a,4
    ld (count),a
    ld hl,$c200
    ld a,$20
    call transfer
    ret c
    ld hl,$ca00
    ld (compareptr),hl
    ld a,4
    ld (samplesleft),a
multicheck:
    ld a,1
    ld (count),a
    ld hl,(compareptr)
    ld a,$20
    call transfer
    ret c
    ld hl,(compareptr)
    ld de,512
    add hl,de
    ld (compareptr),hl
    call inclba
    ld a,(samplesleft)
    dec a
    ld (samplesleft),a
    jp nz,multicheck
    ld hl,$c200
    ld de,$ca00
    ld bc,2048
    call compare
    ret c
    ld hl,vermsg
    call puts
    call setzero
    ld a,4
    ld (count),a
    ld a,$40
    ld hl,$c200
    call transfer
    ret
readpair:
    ld a,1
    ld (count),a
    ld hl,$c200
    ld a,$20
    call transfer
    ret c
    ld hl,$c400
    ld a,$20
    call transfer
    ret c
    ld hl,$c200
    ld de,$c400
    ld bc,512
    jp compare
; Full surface scan via PIO in 512-byte increments; space abort.
fullscan:
    call preflight
    ret c
    ld hl,scanmsg
    call puts
    call setzero
    call scanprogress
scanloop:
    call readpair
    ret c
    call inclba
    call inrange
    jp nc,scanend
    ld bc,$7ffe
    in a,(c)
    bit 0,a
    jp z,aborttest
    ld a,(lbalo)
    or a
    jp nz,scanloop
    call scanprogress
    jp scanloop
scanend:
    call scanprogress
    or a
    ret
aborttest:
    ld a,$fd
    ld (stage),a
    scf
    ret
; Direct write: 2 sectors, deterministic patterns, restore and re-read.
writecapacity:
    ld hl,(caphi)
    ld a,h
    or l
    ret nz
    ld hl,(caplo)
    ld de,4
    or a
    sbc hl,de
    ret nc
    jp unsupported
directwrite:
    call preflight
    ret c
    call writecapacity
    ret c
    ld hl,0
    ld (writepassed),hl
    ld hl,writemsg
    call puts
    call setzero
    ld hl,1
    ld (lbalo),hl
    call writeregionif
    ret c
    ; paired sectors crossing 8/16/20-bit LBA boundaries
    ld hl,255
    ld (lbalo),hl
    call writeregionif
    ret c
    ld hl,65535
    ld (lbalo),hl
    ld hl,0
    ld (lbahi),hl
    call writeregionif
    ret c
    ld hl,65535
    ld (lbalo),hl
    ld hl,15
    ld (lbahi),hl
    call writeregionif
    ret c
    ; last two sectors (only on explicitly authorized spare media)
    ld hl,(caplo)
    ld de,3
    or a
    sbc hl,de
    ld (lbalo),hl
    ld hl,(caphi)
    ld de,0
    sbc hl,de
    ld (lbahi),hl
    jp writeregionif
writeregionif:
    ; verify end of pair < capacity, then return to start
    ld hl,(lbalo)
    push hl
    ld hl,(lbahi)
    push hl
    call inclba
    call inclba
    call inrange
    pop hl
    ld (lbahi),hl
    pop hl
    ld (lbalo),hl
    jp nc,skipok
    jp directregion
directregion:
    call backup2
    ret c
    xor a
    ld (patternid),a
    ld (failed),a
patloop:
    call writeprogress
    call fillpattern
    ld a,2
    ld (count),a
    ld hl,$d000
    ld a,$30
    call transfer
    jp c,regionfail
    ld hl,$c200
    ld a,$20
    call transfer
    jp c,regionfail
    ld hl,$d000
    ld de,$c200
    ld bc,1024
    call compare
    jp c,regionfail
    call checkguards
    jp c,regionfail
    ld hl,(writepassed)
    inc hl
    ld (writepassed),hl
    ld a,(patternid)
    inc a
    ld (patternid),a
    cp 21
    jp nz,patloop
    jp restore2
regionfail:
    ld hl,(stage)
    ld (savedfail),hl
    ld hl,(errorreg)
    ld (savedfail+2),hl
    ld a,1
    ld (failed),a
    jp restore2
backup2:
    ld hl,(lbalo)
    ld de,(lbahi)
    ld a,h
    or l
    or d
    or e
    jp z,unsupported
    call guardaddr
    ld a,4
    ld (count),a
    ld hl,$e000
    ld a,$20
    call transfer
    jp c,guarderror
    ld hl,$e800
    ld a,$20
    call transfer
    jp c,guarderror
    ld hl,$e000
    ld de,$e800
    ld bc,2048
    call compare
    jp c,guarderror
    call targetaddr
    ld hl,$e200
    ld de,$c800
    ld bc,1024
    ldir
    or a
    ret
guardaddr:
    ld hl,(lbalo)
    ld (targetlo),hl
    ld hl,(lbahi)
    ld (targethi),hl
    ld hl,(lbalo)
    ld de,1
    or a
    sbc hl,de
    ld (lbalo),hl
    ld hl,(lbahi)
    ld de,0
    sbc hl,de
    ld (lbahi),hl
    ret
targetaddr:
    ld hl,(targetlo)
    ld (lbalo),hl
    ld hl,(targethi)
    ld (lbahi),hl
    ret
guarderror:
    push af
    call targetaddr
    pop af
    ret
checkguards:
    call guardaddr
    ld a,4
    ld (count),a
    ld hl,$e800
    ld a,$20
    call transfer
    jp c,guarderror
    call targetaddr
    ld hl,$e000
    ld de,$e800
    ld bc,512
    call compare
    ret c
    ld hl,$e600
    ld de,$ee00
    ld bc,512
    call compare
    ret
restore2:
    ; No commands into outstanding BSY/DRQ, keep backup in RAM.
    ld a,(status)
    and $88
    jp nz,restorebad
    ld a,2
    ld (count),a
    ld hl,$c800
    ld a,$30
    call transfer
    jp c,restorebad
    call guardaddr
    ld a,4
    ld (count),a
    ld hl,$e800
    ld a,$20
    call transfer
    jp c,restorebad
    ld hl,$e000
    ld de,$e800
    ld bc,2048
    call compare
    jp c,restorebad
    call targetaddr
    ld a,(failed)
    or a
    jp z,writeprogress
    ld hl,(savedfail)
    ld (stage),hl
    ld hl,(savedfail+2)
    ld (errorreg),hl
    ld a,14
    call atrow
    ld hl,restoredmsg
    call puts
    scf
    ret
restorebad:
    ld a,$37
    ld (stage),a
    ld a,1
    ld (locked),a
    scf
    ret
savedfail:
    defs 4
writeprogress:
    ld a,11
    call atrow
    ld hl,lbalabel
    call puts
    ld hl,(lbahi)
    call hexword
    ld hl,(lbalo)
    call hexword
    ld a,12
    call atrow
    ld hl,writepassedmsg
    call puts
    ld hl,(writepassed)
    call hexword
    or a
    ret
writepassedmsg:
    db 80,97,116,116,101,114,110,115,32,118,101,114,105,102,105,101,100,58,32,0
writepassed:
    dw 0
targetlo:
    dw 0
targethi:
    dw 0
; Fill 1024 bytes with 20 fixed/walking patterns and an address-related ramp.
fillpattern:
    ld a,(patternid)
    cp 20
    jp z,ramp
    ld e,a
    ld d,0
    ld hl,patterns
    add hl,de
    add hl,de
    ld b,(hl)
    inc hl
    ld c,(hl)
    ld hl,$d000
    ld de,512
fillloop:
    ld (hl),b
    inc hl
    ld (hl),c
    inc hl
    dec de
    ld a,d
    or e
    jp nz,fillloop
    ret
ramp:
    ld hl,$d000
    ld de,1024
    ld a,(lbalo)
    ld b,a
    ld a,(lbahi)
    xor b
    ld b,a
ramploop:
    ld a,l
    xor h
    xor b
    ld (hl),a
    inc hl
    dec de
    ld a,d
    or e
    jp nz,ramploop
    ret
; Native driver header configuration from IDENTIFY CHS. Start cylinder 0,
; head 0, master. Call relocated official INST/ENTRY1/ENTRY2.
; Kernel shim only implements g_cnfg (#10), vector +42 is RET.
driverinit:
    ld hl,($c006)
    ld a,h
    or a
    jp nz,unsupported
    ld a,l
    or a
    jp z,unsupported
    cp 17
    jp nc,unsupported
    ld ($b010),a
    ld b,a
    ld hl,($c00c)
    ld a,h
    or a
    jp nz,unsupported
    ld a,l
    or a
    jp z,unsupported
    cp 128
    jp nc,unsupported
    ld ($b011),a
    ld e,a
    ld d,0
    ld hl,0
geomloop:
    add hl,de
    djnz geomloop
    add hl,hl
    ld ($b022),hl
    ld (cylblocks),hl
    ld hl,0
    ld ($b012),hl
    ld ($b026),hl
    ld a,$a0
    ld ($b028),a
    ld a,$30
    ld (stage),a
    call savealt
    xor a
    call $b029
    jp driverexit
; savealt must preserve return address: use RAM values, not stack.
savealt:
    exx
    ld (altbc),bc
    ld (altde),de
    ld (althl),hl
    exx
    ex af,af'
    push af
    pop hl
    ld (altaf),hl
    ex af,af'
    ret
driverexit:
    ld (drivercode),a
    push af
    pop hl
    ld a,l
    ld (drvflags),a
    push hl
    pop af
    push af
    exx
    ld bc,(altbc)
    ld de,(altde)
    ld hl,(althl)
    exx
    ld hl,(altaf)
    push hl
    ex af,af'
    pop af
    ex af,af'
    pop af
    push af
    ld bc,$80f0
    in a,(c)
    ld (status),a
    xor a
    ld (errorreg),a
    ld a,(status)
    bit 7,a
    jp nz,drvret
    bit 0,a
    jp z,drvret
    ld bc,$8030
    in a,(c)
    ld (errorreg),a
drvret:
    pop af
    ei
    ret
shim:
    exx
    ld hl,vector
    exx
    ret
drvread:
    ld (drvptr),hl
    ld (drvblock),de
    ld (drvcount),bc
    call savealt
    ld hl,(drvptr)
    ld de,(drvblock)
    ld bc,(drvcount)
    di
    call $b087
    jp driverexit
drvwrite:
    ld (drvptr),hl
    ld (drvblock),de
    ld (drvcount),bc
    call savealt
    ld hl,(drvptr)
    ld de,(drvblock)
    ld bc,(drvcount)
    di
    call $b0c6
    jp driverexit
; Driver comparison: three blocks starting at odd or even block. Reference
; is two directly read physical sectors; odd block uses offset 256.
blocktolba:
    ld hl,(block)
    srl h
    rr l
    ld (lbalo),hl
    ld hl,0
    ld (lbahi),hl
    ; ensure BOTH sectors are valid, skip if too small
    call inclba
    call inclba
    call inrange
    jp nc,blockskip
    ld hl,(lbalo)
    dec hl
    dec hl
    ld (lbalo),hl
    or a
    ret
blockskip:
    scf
    ret
skipok:
    or a
    ret
driverfullscan:
    call preflight
    ret c
    ld hl,driverscanmsg
    call puts
    call driverinit
    ret c
    call drvcheck
    ret c
    ld hl,0
    ld (block),hl
    ld (drvsectors),hl
    call drvprogress
drvscanloop:
    ld hl,(block)
    srl h
    rr l
    ld (lbalo),hl
    ld hl,0
    ld (lbahi),hl
    call inrange
    jp nc,drvscanend
    ld a,1
    ld (count),a
    ld hl,$c200
    ld a,$20
    call transfer
    ret c
    ld a,$32
    ld (stage),a
    ld hl,$c600
    ld de,(block)
    ld bc,$0200
    call drvread
    ret c
    call drvcheck
    ret c
    ld hl,$c200
    ld de,$c600
    ld bc,512
    call compare
    ret c
    ld hl,(drvsectors)
    inc hl
    ld (drvsectors),hl
    ld hl,(block)
    inc hl
    inc hl
    ld (block),hl
    ld a,h
    or l
    jp z,drvscanend
    ld bc,$7ffe
    in a,(c)
    bit 0,a
    jp z,aborttest
    ld a,(block)
    or a
    jp nz,drvscanloop
    call drvprogress
    jp drvscanloop
drvscanend:
    call drvprogress
    or a
    ret
; Original driver writes single even, single odd, and multi-block spanning
; a track boundary. Direct ATA verifies full two sectors, including untouched
; halves, then restores original data through direct ATA.
driverwrite:
    call preflight
    ret c
    call writecapacity
    ret c
    ld hl,0
    ld (writepassed),hl
    ld hl,driverwritemsg
    call puts
    call driverinit
    ret c
    ld hl,2
    ld (block),hl
    ld a,1
    ld (blockcount),a
    call driverwcase
    ret c
    ld a,2
    ld (blockcount),a
    call driverwcase
    ret c
    ld a,3
    ld (blockcount),a
    call driverwcase
    ret c
    ld hl,3
    ld (block),hl
    ld a,1
    ld (blockcount),a
    call driverwcase
    ret c
    ld a,2
    ld (blockcount),a
    call driverwcase
    ret c
    ld a,3
    ld (blockcount),a
    call driverwcase
    ret c
    ld a,($b011)
    add a,a
    dec a
    ld l,a
    ld h,0
    ld (block),hl
    ld a,3
    ld (blockcount),a
    call driverwcase
    ret c
    ld hl,(cylblocks)
    dec hl
    ld (block),hl
    call driverwcase
    ret c
    ld hl,65531
    ld (block),hl
    call driverwcase
    ret
driverwcase:
    call blocktolba
    jp c,skipok
    call backup2
    ret c
    xor a
    ld (failed),a
    ld (patternid),a
drvpatloop:
    call writeprogress
    ; same 21 data patterns as direct ATA. D400 payload, D000 expectation.
    call fillpattern
    ld hl,$d000
    ld de,$d400
    ld bc,768
    ldir
    ld hl,$c800
    ld de,$d000
    ld bc,1024
    ldir
    ld hl,$d400
    ld de,$d000
    ld a,(block)
    bit 0,a
    jp z,drvexpected
    ld de,$d100
drvexpected:
    ld a,(blockcount)
    ld b,a
    ld c,0
    ldir
    ld a,$33
    ld (stage),a
    ld hl,$d400
    ld de,(block)
    ld a,(blockcount)
    ld b,a
    ld c,0
    call drvwrite
    jp c,regionfail
    call drvcheck
    jp c,regionfail
    ld a,2
    ld (count),a
    ld hl,$c200
    ld a,$20
    call transfer
    jp c,regionfail
    ld hl,$d000
    ld de,$c200
    ld bc,1024
    call compare
    jp c,regionfail
    ; cross check read with original driver as well
    ld hl,$d800
    ld de,(block)
    ld a,(blockcount)
    ld b,a
    ld c,0
    call drvread
    jp c,regionfail
    call drvcheck
    jp c,regionfail
    ld hl,$d400
    ld de,$d800
    ld a,(blockcount)
    ld b,a
    ld c,0
    call compare
    jp c,regionfail
    call checkguards
    jp c,regionfail
    ld hl,(writepassed)
    inc hl
    ld (writepassed),hl
    ld a,(patternid)
    inc a
    ld (patternid),a
    cp 21
    jp nz,drvpatloop
    jp restore2
; Compare BC bytes. Return carry on mismatch.
compare:
    ld a,(de)
    cp (hl)
    jp nz,mismatch
    inc hl
    inc de
    dec bc
    ld a,b
    or c
    jp nz,compare
    or a
    ret
mismatch:
    ld (diff_expected_ptr),hl
    ld (diff_actual_ptr),de
    ld (diff_remaining),bc
    ld a,(hl)
    ld (diff_expected),a
    ld a,(de)
    ld (diff_actual),a
    ld a,$ff
    ld (stage),a
    scf
    ret
; ATA transfer: A command, HL buffer, count=1..4. Supports IDENTIFY,
; READ SECTORS, WRITE SECTORS, READ VERIFY. LBA28.
transfer:
    ld (cmd),a
    ld (ioptr),hl
    di
    xor a
    ld (errorreg),a
    ld a,2
    ld (stage),a
    ld bc,$80d0
    ld a,(chsprobe)
    or a
    jp nz,chshead
    ld a,(lbahi+1)
    and 15
    or $e0
    jp headout
chshead:
    ld a,$a0
headout:
    out (c),a
    ld bc,$80f0
    call settle
    call waitidle
    jp c,atafail
    ld bc,$8050
    ld a,(count)
    out (c),a
    ld (remaining),a
    ld bc,$8070
    ld a,(chsprobe)
    or a
    jp nz,chssector
    ld a,(lbalo)
    jp sectorout
chssector:
    ld a,1
sectorout:
    out (c),a
    ld bc,$8090
    ld a,(lbalo+1)
    out (c),a
    ld bc,$80b0
    ld a,(lbahi)
    out (c),a
    ld a,3
    ld (stage),a
    ld bc,$80f0
    ld a,(cmd)
    out (c),a
    call settle
    ld a,(cmd)
    cp $40
    jp z,complete
sectorloop:
    ld bc,$80f0
    call waitdrq
    jp c,atafail
    ld hl,(ioptr)
    ld d,0
    ld a,(cmd)
    cp $30
    jp z,writewords
    ld a,(iniprobe)
    or a
    jp nz,readini
readwords:
    ld bc,$8010
    in a,(c)
    ld (hl),a
    inc hl
    ld bc,$8011
    in a,(c)
    ld (hl),a
    inc hl
    dec d
    jp nz,readwords
    jp sectordone
readini:
    ld b,0
    ld c,$10
iniloop:
    ini
    inc c
    ini
    dec c
    ld a,b
    or a
    jp nz,iniloop
    inc d
    ld a,d
    cp 2
    jp nz,readini
    jp sectordone
writewords:
    ld a,(hl)
    ld e,a
    inc hl
    ld a,(hl)
    inc hl
    ld bc,$8011
    out (c),a
    ld a,e
    ld bc,$8010
    out (c),a
    dec d
    jp nz,writewords
sectordone:
    ld (ioptr),hl
    ld a,(remaining)
    dec a
    ld (remaining),a
    jp nz,sectorloop
complete:
    ld a,4
    ld (stage),a
    ld bc,$80f0
    call settle
    call waitend
    jp c,atafail
    ei
    or a
    ret
atafail:
    ld a,(status)
    bit 7,a
    jp nz,ataexit
    bit 0,a
    jp z,ataexit
    ld bc,$8030
    in a,(c)
    ld (errorreg),a
ataexit:
    ei
    scf
    ret
settle:
    in a,(c)
    in a,(c)
    in a,(c)
    in a,(c)
    ret
waitidle:
    ld de,0
idleloop:
    in a,(c)
    ld (status),a
    cp $ff
    jp z,pollbad
    bit 7,a
    jp nz,idlenext
    bit 3,a
    jp nz,pollbad
    bit 6,a
    jp nz,pollok
idlenext:
    dec de
    ld a,d
    or e
    jp nz,idleloop
    jp pollbad
waitdrq:
    ld de,0
drloop:
    in a,(c)
    ld (status),a
    cp $ff
    jp z,pollbad
    bit 7,a
    jp nz,drnext
    and $21
    jp nz,pollbad
    ld a,(status)
    bit 3,a
    jp nz,pollok
drnext:
    dec de
    ld a,d
    or e
    jp nz,drloop
    jp pollbad
waitend:
    ld de,0
endloop:
    in a,(c)
    ld (status),a
    cp $ff
    jp z,pollbad
    bit 7,a
    jp nz,endnext
    and $29
    jp nz,pollbad
    jp pollok
endnext:
    dec de
    ld a,d
    or e
    jp nz,endloop
pollbad:
    scf
    ret
pollok:
    or a
    ret
; Number keys 1..6 (6 is in next row). Wait for release.
key:
    ld bc,$f7fe
    in a,(c)
    and 31
    cp 31
    jp nz,key
    ld bc,$effe
    in a,(c)
    and 31
    cp 31
    jp nz,key
    ld bc,$fdfe
    in a,(c)
    and 29
    cp 29
    jp nz,key
    ld bc,$fbfe
    in a,(c)
    bit 1,a
    jp z,key
    ld bc,$7ffe
    in a,(c)
    bit 4,a
    jp z,key
    ld bc,$fefe
    in a,(c)
    bit 3,a
    jp z,key
    ld bc,$fbfe
    in a,(c)
    bit 2,a
    jp z,key
keywait:
    ld bc,$f7fe
    in a,(c)
    and 31
    cp 30
    jp z,key1
    cp 29
    jp z,key2
    cp 27
    jp z,key3
    cp 23
    jp z,key4
    cp 15
    jp z,key5
    ld bc,$effe
    in a,(c)
    bit 0,a
    jp z,key0
    bit 4,a
    jp z,key6
    bit 3,a
    jp z,key7
    bit 2,a
    jp z,key8
    bit 1,a
    jp z,key9
    ld bc,$fdfe
    in a,(c)
    bit 0,a
    jp z,keya
    bit 2,a
    jp z,keyd
    bit 3,a
    jp z,keyf
    bit 4,a
    jp z,keyg
    ld bc,$fefe
    in a,(c)
    bit 3,a
    jp z,keyc
    ld bc,$fbfe
    in a,(c)
    bit 2,a
    jp z,keye
    bit 1,a
    jp z,keyw
    ld bc,$7ffe
    in a,(c)
    bit 4,a
    jp nz,keywait
    ld a,11
    ret
keyf:
    ld a,15
    ret
keyg:
    ld a,16
    ret
keyw:
    ld a,17
    ret
keyc:
    ld a,12
    ret
keyd:
    ld a,13
    ret
keye:
    ld a,14
    ret
keya:
    ld a,10
    ret
key7:
    ld a,7
    ret
key8:
    ld a,8
    ret
key9:
    ld a,9
    ret
key0:
    xor a
    ret
key6:
    ld a,6
    ret
key1:
    ld a,1
    ret
key2:
    ld a,2
    ret
key3:
    ld a,3
    ret
key4:
    ld a,4
    ret
key5:
    ld a,5
    ret
fail:
    ld hl,failmsg
    call puts
    ld a,(stage)
    call hex
    ld a,32
    call putchar
    ld a,(status)
    call hex
    ld a,32
    call putchar
    ld a,(errorreg)
    call hex
    ld a,32
    call putchar
    ld a,(drivercode)
    call hex
    call newline
    ld hl,lbalabel
    call puts
    ld hl,(lbahi)
    call hexword
    ld hl,(lbalo)
    call hexword
    call newline
    ld a,(stage)
    cp $ff
    jp nz,failret
    ld hl,diffmsg
    call puts
    ld hl,(diff_expected_ptr)
    call hexword
    ld a,32
    call putchar
    ld hl,(diff_actual_ptr)
    call hexword
    ld a,32
    call putchar
    ld hl,(diff_remaining)
    call hexword
    call newline
    ld hl,bytesmsg
    call puts
    ld a,(diff_expected)
    call hex
    ld a,32
    call putchar
    ld a,(diff_actual)
    call hex
    call newline
failret:
    ld a,(stage)
    cp $33
    jp nz,faildrq
    ld hl,countmsg
    call puts
    ld bc,$8050
    in a,(c)
    call hex
    call newline
faildrq:
    ld a,(stage)
    cp $37
    jp z,failreturn
    ld a,(status)
    bit 3,a
    jp z,failreturn
    ld hl,resetmsg
    call puts
failreturn:
    scf
    ret
hexword:
    push hl
    ld a,h
    call hex
    pop hl
    ld a,l
    jp hex
puts:
    ld a,(hl)
    or a
    ret z
    call putchar
    inc hl
    jp puts
newline:
    ld a,13
    call putchar
    ret
hex:
    push af
    rrca
    rrca
    rrca
    rrca
    call digit
    pop af
    call digit
    ret
digit:
    and 15
    ld hl,hextab
    ld e,a
    ld d,0
    add hl,de
    ld a,(hl)
    call putchar
    ret

choice:
    db 0

stage:
    db 0

status:
    db 0

errorreg:
    db 0

drivercode:
    db 0

count:
    db 0

remaining:
    db 0

cmd:
    db 0

samplesleft:
    db 0

patternid:
    db 0

failed:
    db 0

blockcount:
    db 0

lbalo:
    dw 0

lbahi:
    dw 0

caplo:
    dw 0

caphi:
    dw 0

spc:
    dw 0

sampleptr:
    dw 0

compareptr:
    dw 0

cylblocks:
    dw 0

block:
    dw 0

drvptr:
    dw 0

drvblock:
    dw 0

drvcount:
    dw 0

altbc:
    dw 0

altde:
    dw 0

althl:
    dw 0

altaf:
    dw 0

ioptr:
    dw 0

vector:
    defs 66
    db $c9
hextab:
    db 48,49,50,51,52,53,54,55,56,57,65,66,67,68,69,70
samples:
    dw 0
    dw 0
    dw 1
    dw 0
    dw 2
    dw 0
    dw 255
    dw 0
    dw 256
    dw 0
    dw 65535
    dw 0
    dw 0
    dw 1
    dw 0
    dw 16
patterns:
    db 0,0,255,255,85,170,170,85,1,0,2,0,4,0,8,0,16,0,32,0,64,0,128,0,0,1,0,2,0,4,0,8,0,16,0,32,0,64,0,128
titlemsg:
    db 32,78,69,77,79,73,68,69,32,68,73,65,71,78,79,83,84,73,67,32,48,46,53,46,52,13,0
menumsg:
    db 13,49,32,76,66,65,43,73,68,32,32,32,32,50,32,67,72,83,32,70,73,88,47,73,78,73,13,51,32,68,82,86,32,49,32,32,32,32,32,52,32,68,82,86,32,50,13,53,32,68,82,86,32,51,32,32,32,32,32,55,32,68,82,86,32,79,68,68,13,54,32,69,88,73,84,32,40,82,69,65,68,32,79,78,76,89,41,13,0
warnmsg:
    db 69,77,80,84,89,47,83,80,65,82,69,32,67,70,32,79,78,76,89,33,13,82,101,112,101,97,116,32,115,101,108,101,99,116,105,111,110,32,116,111,32,119,114,105,116,101,13,0
passmsg:
    db 80,65,83,83,32,45,32,97,108,108,32,99,104,101,99,107,115,32,99,111,109,112,108,101,116,101,100,32,32,32,32,32,0
ctrlmsg:
    db 65,84,65,32,114,101,103,105,115,116,101,114,32,47,32,100,101,118,105,99,101,32,99,104,101,99,107,13,0
identmsg:
    db 73,68,69,78,84,73,70,89,32,68,69,86,73,67,69,13,0
chsmsg:
    db 76,66,65,32,115,105,122,101,32,97,98,115,101,110,116,58,32,67,72,83,32,101,115,116,105,109,97,116,101,13,0
capmsg:
    db 83,101,99,116,111,114,115,58,32,0
readmsg:
    db 82,101,97,100,32,76,66,65,32,98,111,117,110,100,97,114,105,101,115,13,0
multimsg:
    db 52,45,115,101,99,116,111,114,32,80,73,79,32,99,111,109,112,97,114,101,13,0
vermsg:
    db 65,84,65,32,82,69,65,68,32,86,69,82,73,70,89,13,0
scanmsg:
    db 70,85,76,76,32,82,69,65,68,32,84,87,73,67,69,59,32,83,80,65,67,69,32,65,66,79,82,84,13,0
writemsg:
    db 68,73,82,69,67,84,32,80,65,84,84,69,82,78,83,32,47,32,82,69,83,84,79,82,69,13,0
restoremsg:
    db 82,69,83,84,79,82,69,32,84,87,79,32,83,69,67,84,79,82,83,13,0
restoredmsg:
    db 79,114,105,103,105,110,97,108,32,115,101,99,116,111,114,115,32,114,101,115,116,111,114,101,100,0
dangermsg:
    db 82,69,83,84,79,82,69,32,70,65,73,76,69,68,32,45,32,66,65,67,75,85,80,32,73,78,32,82,65,77,0
driverreadmsg:
    db 80,65,84,67,72,69,68,32,105,83,45,68,79,83,32,67,72,83,32,82,69,65,68,13,0
driverwritemsg:
    db 80,65,84,67,72,69,68,32,105,83,45,68,79,83,32,67,72,83,32,87,82,73,84,69,13,0
failmsg:
    db 70,65,73,76,32,83,84,71,47,83,84,47,69,82,82,47,65,58,32,0
driverscanmsg:
    db 73,83,68,79,83,32,68,69,86,73,67,69,32,83,67,65,78,59,32,83,80,65,67,69,32,83,84,79,80,13,0

probe_n:
    db 0
chsprobe:
    db 0
iniprobe:
    db 0
drvflags:
    db 0
diff_expected_ptr:
    dw 0
diff_actual_ptr:
    dw 0
diff_remaining:
    dw 0
diff_expected:
    db 0
diff_actual:
    db 0
chsfixmsg:
    db 67,72,83,32,114,101,97,100,32,45,32,102,105,120,101,100,32,35,56,48,120,120,13,0
chsvarmsg:
    db 67,72,83,32,114,101,97,100,32,45,32,118,97,114,105,97,98,108,101,32,73,78,73,13,0
geommsg:
    db 67,72,83,32,67,47,72,47,83,58,32,0
rawmsg:
    db 82,97,119,32,76,66,65,32,119,111,114,100,115,32,54,49,47,54,48,58,32,0
modelmsg:
    db 77,111,100,101,108,58,32,0
initmsg:
    db 79,114,105,103,105,110,97,108,32,105,83,45,68,79,83,32,73,78,73,84,13,0
probemsg:
    db 66,108,111,99,107,47,99,111,117,110,116,58,32,0
drvretmsg:
    db 68,114,105,118,101,114,32,65,47,70,47,83,84,47,69,82,82,58,32,0
diffmsg:
    db 68,105,102,102,32,82,69,70,47,68,82,86,47,76,69,70,84,58,13,0
bytesmsg:
    db 69,120,112,101,99,116,101,100,47,97,99,116,117,97,108,58,32,0
resetmsg:
    db 68,82,81,32,83,69,84,32,45,32,112,111,119,101,114,32,111,102,102,32,72,68,68,13,0
lbalabel:
    db 76,66,65,58,32,0
comparemsg:
    db 67,111,109,112,97,114,101,32,119,105,116,104,32,100,105,114,101,99,116,32,76,66,65,13,0

; Read matrix. Original driver handles even/odd start and even/odd count
; differently. Seven lengths at each of eight starts, no writes.
; Reference starts at C200 (up to 4 physical sectors); D000-D7FF is the
; driver's destination and guard. Endpoints checked against capacity.
matrix:
    call preflight
    ret c
    call geometry
    call driverinit
    ret c
    call drvcheck
    ret c
    ld hl,0
    ld (matrix_done),hl
    ld (matrix_skip),hl
    ld hl,0
    ld (block),hl
    call matrix_lengths
    ret c
    ld hl,1
    ld (block),hl
    call matrix_lengths
    ret c
    ld a,($b011)
    add a,a
    ld l,a
    ld h,0
    dec hl
    dec hl
    ld (block),hl
    call matrix_lengths
    ret c
    ld hl,(block)
    inc hl
    ld (block),hl
    call matrix_lengths
    ret c
    ld hl,(cylblocks)
    dec hl
    dec hl
    ld (block),hl
    call matrix_lengths
    ret c
    ld hl,(block)
    inc hl
    ld (block),hl
    call matrix_lengths
    ret c
    ld hl,65528
    ld (block),hl
    call matrix_lengths
    ret c
    ld hl,65529
    ld (block),hl
    call matrix_lengths
    ret c
    or a
    ret
matrix_lengths:
    ld a,1
    ld (probe_n),a
matrix_loop:
    call matrix_progress
    call matrix_case
    ret c
    call matrix_progress
    ld a,(probe_n)
    inc a
    ld (probe_n),a
    cp 8
    jp nz,matrix_loop
    or a
    ret
matrix_case:
    ; Last block -> physical sector. 65529 + 7 - 1 = 65535.
    ld hl,(block)
    ld a,(probe_n)
    dec a
    ld e,a
    ld d,0
    add hl,de
    jp c,matrix_skipcase
    srl h
    rr l
    call addbase
    call inrange
    jp nc,matrix_skipcase
    ; Reference sector count = (start parity + count + 1)/2.
    ld a,(block)
    and 1
    ld hl,probe_n
    add a,(hl)
    inc a
    srl a
    ld (count),a
    ld hl,(block)
    srl h
    rr l
    call addbase
    ld hl,$c200
    ld a,$20
    call transfer
    ret c
    ; Clear requested buffer plus guard bytes on both sides.
    ld hl,$cfff
    ld de,$d000
    ld bc,2048
    ld (hl),$a5
    ldir
    ld a,(probe_n)
    ld b,a
    ld c,0
    ld hl,$d000
    ld de,(block)
    ld a,$32
    ld (stage),a
    call matrix_read
    ret c
    call drvcheck
    ret c
    ld hl,$c200
    ld a,(block)
    bit 0,a
    jp z,matrix_even
    ld hl,$c300
matrix_even:
    ld a,(probe_n)
    ld b,a
    ld c,0
    ld de,$d000
    call compare
    ret c
    ; Check entire unwritten tail + leading guard, not just first byte.
    ld a,($cfff)
    cp $a5
    jp nz,guardfail
    ld a,(probe_n)
    add a,$d0
    ld h,a
    ld l,0
    ld a,8
    ld b,a
    ld a,(probe_n)
    ld c,a
    ld a,b
    sub c
    ld b,a
    ld c,0
matrix_guard:
    ld a,(hl)
    cp $a5
    jp nz,guardfail
    inc hl
    dec bc
    ld a,b
    or c
    jp nz,matrix_guard
    ld hl,(matrix_done)
    inc hl
    ld (matrix_done),hl
    or a
    ret
matrix_skipcase:
    ld hl,(matrix_skip)
    inc hl
    ld (matrix_skip),hl
    or a
    ret
guardfail:
    ld a,$34
    ld (stage),a
    scf
    ret
drvcheck:
    ld a,(status)
    and $a9
    jp nz,drvprotocol
    or a
    ret
matrix_progress:
    ld a,11
    call atrow
    ld hl,probemsg
    call puts
    ld hl,(block)
    call hexword
    ld a,32
    call putchar
    ld a,(probe_n)
    call hex
    ld a,12
    call atrow
    ld hl,matrixmsg
    call puts
    ld hl,(matrix_done)
    call hexword
    ld a,32
    call putchar
    ld hl,(matrix_skip)
    call hexword
    ret
scanprogress:
    ld a,10
    call atrow
    ld hl,scanprogressmsg
    call puts
    ld hl,(lbahi)
    call hexword
    ld hl,(lbalo)
    call hexword
    ret
drvprogress:
    ld a,10
    call atrow
    ld hl,drvprogressmsg
    call puts
    ld hl,(drvsectors)
    call hexword
    ret
drvsectors:
    dw 0
matrix_done:
    dw 0
matrix_skip:
    dw 0
name8:
    db 56,32,32,80,65,84,67,72,69,68,32,82,69,65,68,32,77,65,84,82,73,88,0
name9:
    db 57,32,32,65,84,65,32,70,85,76,76,32,82,69,65,68,0
namea:
    db 65,32,32,73,83,45,68,79,83,32,68,69,86,73,67,69,32,83,67,65,78,0
matrixmsg:
    db 80,97,115,115,101,100,47,115,107,105,112,112,101,100,58,32,0
scanprogressmsg:
    db 83,101,99,116,111,114,115,32,114,101,97,100,58,32,0
drvprogressmsg:
    db 83,101,99,116,111,114,115,32,114,101,97,100,58,32,0
abortedmsg:
    db 83,84,79,80,80,69,68,32,45,32,116,101,115,116,32,110,111,116,32,99,111,109,112,108,101,116,101,100,32,32,32,32,0

; Verify configuration of nonzero logical-device base cylinders.
; Raw original header encodes 11-bit cylinder, bit 4 = slave.
; Use only master, with base <= 2047. Reference base is 32-bit LBA.
offsettest:
    call preflight
    ret c
    call geometry
    call driverinit
    ret c
    call drvcheck
    ret c
    ld hl,0
    ld (matrix_done),hl
    ld (matrix_skip),hl
    ld hl,1
    call offsetcase
    ret c
    ld hl,64
    call offsetcase
    ret c
    ld hl,256
    call offsetcase
    ret c
    ld hl,($c002)
    dec hl
    ld a,h
    and $f8
    jp nz,offset_max
    jp offsetcase
offset_max:
    ld hl,2047
    jp offsetcase
offsetcase:
    ; Skip bases outside reported geometry.
    push hl
    ld de,($c002)
    or a
    sbc hl,de
    pop hl
    jp nc,skipoffset
    ld (offsetcyl),hl
    ld a,13
    call atrow
    ld hl,offsetmsg
    call puts
    ld hl,(offsetcyl)
    call hexword
    ; multiply cylinder by physical sectors/cylinder using 32-bit accumulation.
    ld hl,(cylblocks)
    srl h
    rr l
    ld (offsetspc),hl
    ld hl,0
    ld (base_lo),hl
    ld (base_hi),hl
    ld de,(offsetcyl)
    ld a,d
    or e
    jp z,offset_config
offset_mul:
    push de
    ld hl,(base_lo)
    ld de,(offsetspc)
    add hl,de
    ld (base_lo),hl
    ld hl,(base_hi)
    ld de,0
    adc hl,de
    ld (base_hi),hl
    pop de
    dec de
    ld a,d
    or e
    jp nz,offset_mul
offset_config:
    ; use original INST for logical device zero with changed header.
    ld hl,(offsetcyl)
    ld ($b012),hl
    ld a,$30
    ld (stage),a
    call savealt
    xor a
    call $b029
    call driverexit
    ret c
    call drvcheck
    ret c
    ld hl,0
    ld (block),hl
    call matrix_lengths
    ret c
    ld hl,1
    ld (block),hl
    jp matrix_lengths
skipoffset:
    ld hl,(matrix_skip)
    ld de,14
    add hl,de
    ld (matrix_skip),hl
    or a
    ret
addbase:
    ld de,(base_lo)
    add hl,de
    ld (lbalo),hl
    ld hl,(base_hi)
    ld de,0
    adc hl,de
    ld (lbahi),hl
    ret
base_lo:
    dw 0
base_hi:
    dw 0
offsetcyl:
    dw 0
offsetspc:
    dw 0
nameb:
    db 66,32,32,80,65,84,67,72,69,68,32,67,89,76,73,78,68,69,82,32,79,70,70,83,69,84,0
offsetmsg:
    db 66,97,115,101,32,99,121,108,105,110,100,101,114,58,32,0
; Hardware failure isolation and experimental read-only compatibility wrapper.
reproduce:
    call preflight
    ret c
    call geometry
    call driverinit
    ret c
    call drvcheck
    ret c
    ld hl,0
    ld (matrix_done),hl
    ld (matrix_skip),hl
    ld hl,1
    ld (block),hl
    ld a,3
    ld (probe_n),a
    call matrix_progress
    call matrix_case
    ret c
    call matrix_progress
    or a
    ret
matrix_read:
    push af
    ld a,(split_mode)
    or a
    jp nz,split_begin
    pop af
    jp drvread
split_begin:
    pop af
    ld (split_ptr),hl
    ld (split_block),de
    ld a,b
    ld (split_left),a
split_loop:
    ld hl,(split_block)
    bit 0,l
    jp nz,split_one
    ld a,(split_left)
    cp 2
    jp c,split_one
    ld a,2
    jp split_issue
split_one:
    ld a,1
split_issue:
    ld (split_n),a
    ld b,a
    ld c,0
    ld hl,(split_ptr)
    ld de,(split_block)
    ld a,$32
    ld (stage),a
    call drvread
    ret c
    call drvcheck
    ret c
    ld a,(split_n)
    ld e,a
    ld d,0
    ld hl,(split_block)
    add hl,de
    ld (split_block),hl
    ld hl,(split_ptr)
    ld d,e
    ld e,0
    add hl,de
    ld (split_ptr),hl
    ld a,(split_n)
    ld b,a
    ld a,(split_left)
    sub b
    ld (split_left),a
    jp nz,split_loop
    or a
    ret
split_mode:
    db 0
split_ptr:
    dw 0
split_block:
    dw 0
split_left:
    db 0
split_n:
    db 0
namec:
    db 67,32,32,80,65,84,67,72,69,68,32,79,68,68,32,49,32,67,79,85,78,84,32,51,0
named:
    db 68,32,32,83,80,76,73,84,32,82,69,65,68,32,77,65,84,82,73,88,0
namee:
    db 69,32,32,83,80,76,73,84,32,67,89,76,73,78,68,69,82,32,79,70,70,83,69,84,0
countmsg:
    db 82,97,119,32,115,101,99,116,111,114,32,99,111,117,110,116,58,32,0
namef:
    db 70,32,65,84,65,32,87,82,73,84,69,0
nameg:
    db 71,32,105,83,45,68,79,83,32,87,82,73,84,69,0
writewarning:
    db 87,65,82,78,73,78,71,58,32,83,80,65,82,69,32,47,32,69,77,80,84,89,32,67,70,32,79,78,76,89,33,13,68,97,116,97,32,109,97,121,32,98,101,32,108,111,115,116,32,111,110,32,101,114,114,111,114,46,13,87,32,99,111,110,102,105,114,109,115,32,119,114,105,116,101,59,32,111,116,104,101,114,32,99,97,110,99,101,108,115,46,13,0
main_end:

pad $b000
db 41,16,135,176,198,176,81,177,224,4,0,0,252,4,0,0,8,39,223,2,13,2,0,0,105,0,210,0,59,1,164,1
db 118,2,112,2,250,2,0,0,160,243,205,47,176,24,91,254,8,48,29,7,33,18,176,6,0,79,9,17,38,176,237,160
db 237,160,235,43,126,79,230,7,119,62,16,161,246,160,35,119,24,5,219,240,254,80,200,33,0,0,34,80,176,58,40,176
db 211,208,62,12,211,200,6,0,16,254,62,8,211,200,219,240,7,56,251,62,16,211,240,205,111,178,216,243,219,240,203,127
db 32,245,254,80,200,24,214,205,149,176,245,205,161,141,217,1,66,0,9,241,233,205,111,178,216,243,205,23,177,56,22,205
db 96,177,197,205,159,177,193,216,120,183,40,5,205,127,177,24,238,205,114,177,200,205,80,178,216,205,155,178,205,167,178,195
db 208,177,0,0,0,0,205,203,176,24,191,205,111,178,216,243,120,183,40,40,61,229,111,38,0,25,225,56,31,205,23,177
db 218,30,180,205,96,177,197,205,253,177,193,216,120,183,40,5,205,127,177,24,238,205,114,177,200,195,30,180,62,7,55,201
db 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,213,217,225,237,91,34,176,205,68
db 180,0,0,0,0,0,0,0,58,17,176,7,95,175,87,237,82,60,48,251,61,25,235,87,42,38,176,9,123,8,205,139
db 177,8,203,56,95,40,18,56,10,15,56,2,62,255,50,115,177,183,201,15,48,248,4,24,243,4,15,56,239,95,55,201
db 203,59,123,245,58,17,176,147,95,120,147,48,2,175,88,71,241,201,62,0,254,255,200,219,112,95,58,17,176,187,192,30
db 0,217,20,58,16,176,170,32,2,87,35,219,240,254,80,32,250,125,211,144,124,211,176,58,40,176,178,211,208,217,201,213
db 245,60,211,112,123,211,80,62,33,211,240,241,48,10,205,203,177,56,22,205,167,178,24,8,205,203,177,56,12,205,155,178
db 205,155,178,29,32,242,205,208,177,209,201,213,22,8,24,3,213,22,0,219,240,219,240,219,240,219,240,1,0,0,219,240
db 203,127,32,13,203,111,32,14,203,71,32,10,230,8,186,40,8,11,120,177,32,232,62,7,55,209,201,0,0,213,60,211
db 112,48,41,87,205,84,178,56,55,229,33,232,178,205,155,178,205,167,178,225,205,208,177,56,39,122,211,112,123,205,71,178
db 56,30,229,33,232,178,205,186,178,225,24,9,123,205,71,178,56,14,205,186,178,205,186,178,29,40,7,205,203,177,48,242
db 209,201,205,208,177,24,249,211,80,62,49,211,240,195,203,177,123,60,211,112,62,1,211,80,62,33,211,240,195,203,177,229
db 33,232,178,205,186,178,225,201,0,0,0,0,0,0,0,205,161,141,217,1,66,0,9,126,217,254,251,32,14,14,9,215
db 200,14,7,215,238,22,192,62,20,55,201,62,127,219,254,31,63,208,62,127,219,254,31,48,238,175,201,195,232,179,0,0
db 0,0,0,0,0,0,0,6,64,219,16,219,16,16,250,201,205,186,178,219,240,203,95,32,247,201,237,115,229,178,249,6
db 32,14,16,225,124,211,17,237,105,225,124,211,17,237,105,225,124,211,17,237,105,225,124,211,17,237,105,16,230,237,115,226
db 178,33,0,0,49,0,0,201,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
db 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
db 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
db 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
db 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
db 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
db 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
db 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
db 0,0,0,0,0,0,0,0,6,0,14,16,237,162,12,237,162,13,237,162,12,237,162,13,237,162,12,237,162,13,237,162
db 12,237,162,13,237,162,12,237,162,13,237,162,12,237,162,13,237,162,12,237,162,13,237,162,12,237,162,32,205,201,205,80
db 178,216,205,167,178,229,33,232,178,205,155,178,225,205,208,177,216,123,60,211,112,62,1,205,71,178,216,205,186,178,205,95
db 178,195,208,177,122,254,4,32,17,123,183,32,13,124,203,63,203,63,79,6,0,124,230,3,103,201,175,71,79,237,82,3
db 48,251,11,25,201
