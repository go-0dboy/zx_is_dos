from pathlib import Path
import re
r=Path(__file__).resolve().parent
exec(compile((r.parent/'stage38/build-browser.py').read_text().replace("(r/'init.asm')","(r.parent/'stage38/init.asm')"),str(r.parent/'stage38/build-browser.py'),'exec'))
# Integrate the existing Lab39 module. Linking to browser common avoids another copy.
cs=(r.parent/'stage42/manager.asm').read_text().replace('pad $5400','pad $9400')
# Delete does not use a new name. Skip duplicate-name comparison for that mode.
cs=cs.replace('    call advance_range\n    ld hl,(scan_ptr)\n    ld de,10','    call advance_range\n    ld a,($4716)\n    cp 2\n    jr z,root_next\n    ld hl,(scan_ptr)\n    ld de,10',1)
# Independently verify the selected record with the browser snapshot.
cs=cs.replace('manage_type_ok:\n','manage_type_ok:\n    push hl\n    ld de,$4718\n    ld b,16\nmanage_match:\n    ld a,(de)\n    cp (hl)\n    jp nz,error_selection\n    inc de\n    inc hl\n    djnz manage_match\n    pop hl\n')
cs=cs.replace('halt_loop:\n    halt\n    jp halt_loop','halt_loop:\n    jp $a800')
# Return stub at fixed #a800. creator bytes copied into #4000 by UI.
cb,cl=ns['assemble'](cs,0x4000)
creator=cb[:cl['local_end']-0x4000]
assert len(creator)<0x700
assert cb[0x5400:] == (r.parent/'stage37/parent.bin').read_bytes()[0x9400-0x8c20:]
(r/'creator-overlay.bin').write_bytes(creator)
# Add C to root view only; user must see valid MFS before creation.
local=local.replace('key_poll:\n','''key_poll:
    ld a,(level)
    or a
    jr nz,create_key_done
    ld bc,$fefe
    in a,(c)
    bit 3,a
    jp z,create_prompt
create_key_done:
''',1)
# Replace help text for empty root, and expose create on existing root.
def repl(label,new):
 global local
 i=local.index(label+':\n    db ')+len(label+':\n    db ');j=local.index('\n',i)
 local=local[:i]+dbstr(new)+local[j:]
repl('empty_root_title','MFS FOUND - NO LOCAL PARTITIONS\rC CREATE  R RETRY  Q EXIT')
# Existing browser help can fit 32 characters on last row.
repl('help','1-4 OPEN P/N PAGE C EDIT Q')
ui=(r/'create-ui.asm').read_text().replace('creator_len',str(len(creator)))
strings={'create_title':'LOCAL PARTITIONS\rT TRD I IS-DOS R RENAME\rD DELETE LAST X CANCEL\r','size_title':'SIZE x256 KiB (1-9): ','count_title':'TRD COUNT (1-9): ','name_title':'\rNAME (1-6): ','range_title':'RANGE START: ','until_title':'\rEND EXCL: ','confirm_title':'\rY CREATE / Q CANCEL','create_error_title':'FAILED: '}
strings.update({'row_title':'\rROW 1-4: ','old_title':'\rSELECTED: ','edit_title':'\rMETADATA ONLY; DATA KEPT'})
for label,b in strings.items():ui+='\n'+label+':\n    db '+dbstr(b)+'\n'
# Fixed #a800 jump to return handler, then UI code.
full=local+'\nparent_end:\n'+common+'\n pad $9800\n'+overlay+'\n pad $a800\n    jp create_return\n'+ui
code,syms=ns['assemble'](full,0x8c20)
assert syms['parent_end']<0x9400 and len(code)+0x8c20<0xaf00
(r/'parent.bin').write_bytes(code[:0x95dc-0x8c20])
(r/'init-overlay.bin').write_bytes(code[0x9800-0x8c20:0x9800-0x8c20+527])
(r/'create-ui.bin').write_bytes(code[0xa800-0x8c20:])
(r/'parent.h').write_text(''.join(f'#define P_{k.upper()} 0x{syms[k]:04x}\n' for k in ('key_poll','keywait','parent_end','page','level','table_ptr','root_reload','error_wait','retry_release','root_empty','plan_status','plan_spt','plan_start','plan_len','init_prompt','init_poll','init_yes_release','init_result','init_verified','create_prompt','create_type','create_digit','name_keys','create_confirm','create_return','ui_result','create_found','keyboard','manage_select','manage_preview','ui_mode','create_error_wait'))+f'#define P_LEN {len(code)}\n')
print('creator',len(creator),'ui',len((r/'create-ui.bin').read_bytes()))
