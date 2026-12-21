from pathlib import Path
import re
r=Path(__file__).parent
s=(r/'../stage11/probe.asm').read_text()
# Only bitmap scratch, no writes into bank 2; code in bottom third, buffers in middle third.
mapping={0x8000:0x4c20,0xbff0:0x5800,0x9000:0x4c00,0x9001:0x4c01,0x9010:0x4c10,0x9018:0x4c18,
         0xa000:0x4800,0xa063:0x4863,0xa078:0x4878,0xa07a:0x487a,
         0xa200:0x4800,0xa3fe:0x49fe,0xa3be:0x49be,0xa600:0x4800,0xa9fe:0x4bfe,
         0xaa00:0x4800,0xadfc:0x4bfc,0xadfe:0x4bfe}
s=re.sub(r'\$([0-9a-f]{4})\b',lambda m:'$%04x'%mapping.get(int(m[1],16),int(m[1],16)),s,flags=re.I)
# Rewrite stale source comments.
s=s[s.index('org $4c20'):]
s='; Lab12: screen-only RAM; bitmap 4800-4BFF shared MFS table; 4C00-4C1F status, 4C20 code; SP 5800.\n'+s
# 4 entries per page, 16 pages. Display exactly top 8 text rows.
a=s.index('    ld a,(page)\n    ld l,a');b=s.index('    ld de,(table_ptr)',a)
s=s[:a]+'''    ld a,(page)
    ld l,a
    ld h,0
'''+6*'    add hl,hl\n'+s[b:]
s=s.replace('    cp 7\n    jr nz,row_slot\n    ld a,(row_index)\n    cp 8','    cp 15\n    jr nz,row_slot\n    ld a,(row_index)\n    cp 4',1)
s=s.replace('    cp 9\n    jr nz,render_row','    cp 5\n    jr nz,render_row',1)
a=s.index('    bit 2,a\n    ld e,7');b=s.index('    ld bc,$f7fe',a);s=s[:a]+s[b:]
s=s.replace('    inc e\n    bit 4,a\n    jp z,select_row\n    jr key_poll','    jr key_poll',1)
s=s.replace('    and 7\n    ld (page),a','    and 15\n    ld (page),a')
s=s.replace('    add a,7\n    and 15','    add a,15\n    and 15')
# select_row has three doubles, reduce to two.
a=s.index('select_row:');b=s.index('    add a,e',a)
s=s[:a]+s[a:b].replace('    add a,a\n    add a,a\n    add a,a','    add a,a\n    add a,a')+s[b:]
# Clear top third visible; bottom two thirds have scratch bitmap but use black-on-black attributes.
s=s.replace('    ld bc,6143','    ld bc,2047',1)
s=s.replace('    ld bc,767\n    ld (hl),56\n    ldir','''    ld bc,255
    ld (hl),56
    ldir
    ld hl,$5900
    ld de,$5901
    ld bc,511
    ld (hl),63
    ldir''',1)
# Force glyph confinement even when adding future labels; cannot scribble into executable scratch.
s=s.replace('glyph:\n    push af','''glyph:
    push af
    ld a,(cursor_y)
    cp 8
    jr c,glyph_visible
    pop af
    ret
glyph_visible:
    pop af
    push af''',1)
def string(label,value):
 global s
 s=re.sub(r'^'+label+r':\n    db [^\n]+',label+':\n    db '+','.join(map(str,value.encode('ascii')+b'\0')),s,flags=re.M)
# Drop separate title row: local/disk title show page, header next, <=4 entries, then two help lines.
s=s.replace('    ld hl,title\n    call puts\n','',1)
string('title','')
string('local_title','MFS PARTITIONS PAGE ')
string('disk_title','TRD COLLECTION PAGE ')
string('columns','\r# TY NAME   START    SECTORS\r')
string('help','1-4 OPEN N/P PAGE R/0 BACK Q\rREAD ONLY HEX LBA / 512B COUNT')
(r/'probe.asm').write_text(s)
