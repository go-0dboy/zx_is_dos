"""Add read-only triage to the Lab35 browser, preserving the valid-MFS flow."""
from pathlib import Path
import runpy,re,subprocess
r=Path(__file__).resolve().parent
src=r.parent/'stage33/build-parent.py'
s=src.read_text()
a="local,common=src[:i],src[i:].replace('pad $5400','pad $9400',1)"
b=r'''
def patch(a,b):
    global local
    assert local.count(a)==1,a
    local=local.replace(a,b)
patch('    jp nz,error_mbr\n    ld hl,$49be','    jp nz,error_bad_sig\n    ld hl,$49be')
patch('    djnz mbr_scan\n    jp error_mbr','    djnz mbr_scan\n    jp error_no_mfs')
patch('    jp nz,error_collection\n    xor a\n    ld (level),a', """    jr nz,check_blank_root
    xor a
    jr mfs_root_ready
check_blank_root:
    ; Original ProfROM creates the MBR container before its first local
    ; descriptor. Its untouched two-sector local table is all-zero.
    ld hl,$4800
    ld bc,1024
blank_root_loop:
    ld a,(hl)
    or a
    jp nz,error_collection
    inc hl
    dec bc
    ld a,b
    or c
    jr nz,blank_root_loop
    ld a,1
mfs_root_ready:
    ld (root_empty),a
    xor a
    ld (level),a""")
patch('render:\n    call clear', """render:
    call clear
    ld a,(root_empty)
    or a
    jr z,render_regular
    ld hl,empty_root_title
    call puts
    jp set_browser_ready
render_regular:""")
patch('    ld hl,help\n    call puts\n    ld a,$a5','    ld hl,help\n    call puts\nset_browser_ready:\n    ld a,$a5')
patch('select_row:\n    ld a,(level)', """select_row:
    ld a,(root_empty)
    or a
    jp nz,keywait
    ld a,(level)""")
patch('error_mbr:\n    ld a,$e2\n    jp finish', """error_bad_sig:
    ; Sector 0 read successfully. Separate a zero sector from a nonzero
    ; format without MBR signature. Neither case authorizes writing.
    ld hl,$4800
    ld bc,512
classify_zero:
    ld a,(hl)
    or a
    jr nz,bad_signature_nonzero
    inc hl
    dec bc
    ld a,b
    or c
    jr nz,classify_zero
    ld hl,blank_title
    ld a,$e8
    jp status_page
bad_signature_nonzero:
    ld hl,bad_sig_title
    ld a,$e2
    jp status_page
error_no_mfs:
    ld hl,no_mfs_title
    ld a,$e7
    jp status_page
status_page:
    ld ($4c00),a
    push hl
    call clear
    pop hl
    call puts
    ld hl,context_capacity
    call puts
    ld hl,capacity
    call hex32
    call newline
    ld hl,context_types
    call puts
    ld hl,$49c2
    ld b,4
context_type_loop:
    ld a,(hl)
    call hex8
    ld a,32
    call glyph
    ld de,16
    add hl,de
    djnz context_type_loop
    ld hl,context_help
    call puts
    jp error_release
""")
patch('error_wait:\n    ld bc,$fbfe\n    in a,(c)\n    bit 0,a\n    jr nz,error_wait\n    jp return_menu', """error_wait:
    ld bc,$fbfe
    in a,(c)
    bit 0,a
    jp z,return_menu
    bit 3,a
    jr nz,error_wait
retry_release:
    ld bc,$00fe
    in a,(c)
    and 31
    cp 31
    jr nz,retry_release
    jp $4c20
""")
def db(label,b):return label+':\n    db '+','.join(map(str,b+b'\0'))+'\n'
local+='\nroot_empty:\n    db 0\n'
for label,b in {
    'empty_root_title':b'MFS FOUND - NO LOCAL PARTITIONS\rCREATION NOT IN THIS BUILD\rR RETRY  Q EXIT',
    'blank_title':b'NO MFS - LBA0 ALL ZERO\rNO WRITES; NOT PROOF OF EMPTY HDD\r',
    'bad_sig_title':b'MBR SIGNATURE INVALID\rNONZERO LBA0 - KEEP DATA\r',
    'no_mfs_title':b'NO MFS PRIMARY TYPE 53\rEXISTING LAYOUT NOT CHANGED\r',
    'context_capacity':b'LBA SECTORS: ',
    'context_types':b'MBR TYPES: ',
    'context_help':b'\rR RETRY  Q EXIT\rREAD ONLY'
}.items():local+='\n'+db(label,b)
'''
assert s.count(a)==1
# Execute the bounded relocation already validated in Lab33, not its original artifact directory.
# NAV code and modal bridge in Lab35 are kept unchanged.
s=s.replace(a,a+'\n'+b)
s=s.replace("    jr nz,context_no\n    call $d400","    jr nz,context_no\n    ld a,(root_empty)\n    or a\n    jp nz,keywait\n    call $d400")

s=s.replace("(r/'nav.h').read_text()","(r.parent/'stage33/nav.h').read_text()")
s=s.replace("'table_ptr','root_reload'","'table_ptr','root_reload','error_wait','retry_release','root_empty'")
subprocess.run(['python3',str(r.parent/'stage33/build-nav.py')],check=True)
exec(compile(s,str(src),'exec'))
