from pathlib import Path
r=Path(__file__).parent
old=(r/'../stage4/probe.asm').read_text()
prefix=old[:old.index('    ; read original Scorpion mount')]
prefix=prefix.replace('    di\n','    di\n    ld bc,$7ffd\n    ld a,$10\n    out (c),a\n',1)
prefix=prefix.replace('    ; MBR, first primary','root_reload:\n    ; MBR, first primary')
prefix+='    xor a\n    ld (level),a\n    ld (page),a\n    ld hl,$a600\n    ld (table_ptr),hl\n    jp render\n'
helpers=old[old.index('; Compare B bytes'):]
errors=old[old.index('error_geometry:'):old.index('; Compare B bytes')]
errors=errors[:errors.index('finish:')]+'''finish:
    ld ($9000),a
    push af
    call clear
    ld hl,msg_error
    call puts
    pop af
    call hex8
    halt
    jp finish

'''
# No text strings in minimal assembler: build numeric db separately.
(r/'probe.asm').write_text(prefix+(r/'manager.asm').read_text()+errors+helpers)
