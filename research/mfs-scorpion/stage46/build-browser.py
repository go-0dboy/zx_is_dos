from pathlib import Path
import json
r=Path(__file__).resolve().parent
s=(r.parent/'stage43/build-browser.py').read_text()
s=s.replace("(r/'create-ui.asm')","(r.parent/'stage43/create-ui.asm')")
needle="# Fixed #a800 jump to return handler, then UI code."
insert=r"""
# Root selection stores immutable descriptor before replacing root table.
old='    ld a,(level)\n    or a\n    jp nz,keywait\n    ld a,(page)'
assert local.count(old)==1
local=local.replace(old,old.replace('jp nz,keywait','jp nz,copy_select'))
old='    cp 63\n    jp nc,keywait\n    ld l,a'
assert local.count(old)==1
local=local.replace(old,old.replace('    ld l,a','    ld (copy_collection),a\n    ld l,a'))
old='    cp 1\n    jp nz,keywait\n    inc hl'
assert local.count(old)==1
local=local.replace(old,'''    cp 1
    jp nz,keywait
    push hl
    ld de,copy_root_snapshot
    ld bc,16
    ldir
    pop hl
    inc hl''')
# Distinct action hint for child view, root remains C EDIT.
local=local.replace('    ld hl,help\n    call puts','    ld a,(level)\n    or a\n    ld hl,help\n    jr z,copy_help_ready\n    ld hl,copy_help\ncopy_help_ready:\n    call puts')
local+='\ncopy_help:\n    db '+dbstr('1-4 COPY P/N PAGE R BACK Q')+'\n'
copy=(r/'copy-ui.asm').read_text()
def fletcher(b):
    h=l=0
    for v in b:l=(l+v)&255;h=(h+l)&255
    return h*256+l
for name in ('reader','writer'):
    b=(r/(name+'.bin')).read_bytes()
    copy=copy.replace(name+'_len',str(len(b))).replace(name+'_sum',str(fletcher(b)))
for label,value in {'copy_title':'COPY TRD\r','copy_options':'\rF FDD -> MFS\rB MFS -> FDD\rQ CANCEL','copy_no_rom':'COPY REQUIRES LAB ROM\rANY KEY BACK','copy_bad_module':'COPY MODULE ERROR\rANY KEY BACK','copy_from':'INSERT SOURCE TRD IN A\r','copy_to':'INSERT TARGET TRD IN A\r','copy_overwrite':'OVERWRITES DESTINATION\rY CONFIRM / Q CANCEL','copy_status_text':'COPY STATUS: ','copy_tracks_text':'\rTRACKS (HEX): ','copy_end_text':'\rANY KEY BACK'}.items():copy+='\n'+label+':\n    db '+dbstr(value)+'\n'
ui+=copy
"""
assert s.count(needle)==1
s=s.replace(needle,insert+'\n'+needle)
s=s.replace('jp create_return\\n\'+ui','jp create_return\\n    jp copy_return\\n\'+ui')
s=s.replace("'create_error_wait'))","'create_error_wait','copy_select','copy_direction','copy_confirm_poll','copy_return','copy_wait','copy_status','copy_tracks','copy_verified','copy_invoke','copy_root_snapshot','copy_disk_snapshot'))")
exec(compile(s,str(r.parent/'stage43/build-browser.py'),'exec'))
