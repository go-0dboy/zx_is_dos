"""Extend Lab37 browser with explicitly confirmed new-container action."""
from pathlib import Path
import re
r=Path(__file__).resolve().parent
exec(compile((r.parent/'stage37/build-browser.py').read_text(),str(r.parent/'stage37/build-browser.py'),'exec'))
# Same local scope and assembler as the prior generator.
assert local.count('error_wait:\n')==1
local=local.replace('error_wait:\n','''error_wait:
    ld a,($8c00)
    cp $e8
    jr nz,init_key_done
    ld a,(plan_status)
    cp 1
    jr nz,init_key_done
    ld bc,$dffe
    in a,(c)
    bit 2,a
    jp z,init_prompt
init_key_done:
''')
# Existing 8-line display; only offer I on successful preflight.
def dbstr(s):return ','.join(str(x) for x in s.encode()+b'\0')
old='plan_clean:\n    db '
i=local.index(old)+len(old); j=local.index('\n',i)
local=local[:i]+dbstr('\r4 META ZERO ONLY. I INIT')+local[j:]
# Copy tested initializer, relocating its buffers and local symbols (common code already mapped).
init=(r/'init.asm').read_text().split('org $4000\n',1)[1]
init=init.replace('    di\n    ld sp,$5800\n','')
init=init.replace('    ld ($4700),a','    ld (init_result),a').replace('    ld ($4701),a','    ld (init_verified),a').replace('    ld a,($4704)','    ld a,$59')
init=init.replace('    halt','    jp init_finished')
names=re.findall(r'^([a-z_]+):',init,re.M)
for n in sorted(names,key=len,reverse=True):init=re.sub(r'\b'+n+r'\b','new_'+n,init)
init=re.sub(r'\$([0-9a-f]{4})\b',lambda m:f'${int(m[1],16)+0x4000:04x}' if 0x4800<=int(m[1],16)<=0x4bff else m[0],init)
overlay='''init_prompt:
    call clear
    ld hl,init_confirm_text
    call puts
init_release:
    ld bc,$00fe
    in a,(c)
    and 31
    cp 31
    jr nz,init_release
init_poll:
    ld bc,$fbfe
    in a,(c)
    bit 0,a
    jp z,retry_release
    ld bc,$dffe
    in a,(c)
    bit 4,a
    jr nz,init_poll
init_yes_release:
    ld bc,$00fe
    in a,(c)
    and 31
    cp 31
    jr nz,init_yes_release
'''+init+'''
init_finished:
    ld a,(init_result)
    cp $a5
    jp z,$8c20
    call clear
    ld hl,init_failure
    call puts
    ld a,(init_result)
    call hex8
    ld hl,init_failure_help
    call puts
    jp error_release
init_result:
    db 0
init_verified:
    db 0
init_confirm_text:
    db '''+dbstr('INITIALIZE NEW MFS?\rONLY FOR EMPTY HDD!\rOTHER DATA MAY BE LOST.\rY CONFIRM   Q CANCEL')+'''
init_failure:
    db '''+dbstr('INIT FAILED: ')+'''
init_failure_help:
    db '''+dbstr('\rR RETRY READ / Q EXIT')+'\n'
code,syms=ns['assemble'](local+'\nparent_end:\n'+common+'\n pad $9800\n'+overlay,0x8c20)
assert syms['parent_end']<0x9400 and len(code)+0x8c20<0xa000
(r/'parent.bin').write_bytes(code[:0x95dc-0x8c20])
assert (r/'parent.bin').read_bytes()[0x9400-0x8c20:]==(r.parent/'stage37/parent.bin').read_bytes()[0x9400-0x8c20:]
(r/'init-overlay.bin').write_bytes(code[0x9800-0x8c20:])
(r/'parent.h').write_text(''.join(f'#define P_{k.upper()} 0x{syms[k]:04x}\n' for k in ('key_poll','keywait','parent_end','page','level','table_ptr','root_reload','error_wait','retry_release','root_empty','plan_status','plan_spt','plan_start','plan_len','init_prompt','init_poll','init_yes_release','init_result','init_verified'))+f'#define P_LEN {len(code)}\n')
print('init overlay',len(code[0x9800-0x8c20:]))
