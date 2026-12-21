"""Fresh-data-only variant of Lab18 driver: no mounted SYSTEM and both MOA sectors zero."""
from pathlib import Path
import subprocess
r=Path(__file__).resolve().parent
old=r.parent/'stage18'
for n in ('assembler.py','extract-driver.py','symbols.h','croc_model.h'):
 (r/n).write_bytes((old/n).read_bytes())
s=(old/'lba-driver.asm').read_text()
assert s.count('call check_mount_crc')==2
s=s.replace('call check_mount_crc','call fresh_empty_moa')
s=s.replace('    ld a,(device_map+23)\n    cp 1\n    jp nz,scan_bad','''    ; Fresh-only profile: no SYSTEM mapping and D must be available.
    ld a,(device_map+23)
    or a
    jp nz,scan_bad
    ld a,(device_map+31)
    or a
    jp z,scan_bad''')
s=s.replace('check_mount_crc:', '''fresh_empty_moa:
    ld hl,sector_buf
    ld bc,512
fresh_moa_loop:
    ld a,(hl)
    or a
    jr nz,fresh_moa_bad
    inc hl
    dec bc
    ld a,b
    or c
    jr nz,fresh_moa_loop
    ret
fresh_moa_bad:
    scf
    ret
check_mount_crc:''')
# CREATE on the measured 1024-block volume uses root block 2 (one bitmap block),
# rather than Lab18's 4096-block root block 3. Restrict this profile precisely.
a,b=s.split('volume_ready:',1);v,c=b.split('blank_volume:',1)
v=v.replace('ld de,7','ld de,1024',1).replace('sbc hl,de\n    jp c,volume_bad','sbc hl,de\n    jp nz,volume_bad',1)
v=v.replace('ld de,3','ld de,2').replace('ld hl,3','ld hl,2').replace('    inc bc\n    inc bc\n    inc bc','    inc bc\n    inc bc')
v=v.replace('ld hl,sector_buf+256\n    ld de,root_name','ld hl,sector_buf\n    ld de,root_name')
for off in (270,271,272,273,288,302,304,305):v=v.replace(f'sector_buf+{off}',f'sector_buf+{off-256}')
v=v.replace('ld de,768','ld de,512')
s=a+'volume_ready:'+v+'blank_volume:'+c
(r/'lba-driver.asm').write_text(s)
b=(old/'build-driver.py').read_text().replace("body[sym['maintenance_slot']-0x1000]=4","body[sym['maintenance_slot']-0x1000]=2")
(r/'build-driver.py').write_text(b)
subprocess.run(['python3','extract-driver.py'],cwd=r,check=True)
subprocess.run(['python3','build-driver.py'],cwd=r,check=True)
s=(old/'prepare-dsk.py').read_text().replace('assert len(p)==5782','assert 5782<=len(p)<6000')
(r/'prepare-dsk.py').write_text(s)
for n in ('mfs-lba','mfs-lba-maint'):
 subprocess.run(['python3','prepare-dsk.py',n+'.blk',n+'.DSK'],cwd=r,check=True)
for p in ('format','shell'):
 s=(old/(p+'-run.c')).read_text().replace('38408','2307').replace('40456','2819').replace('43008','2819')
 (r/(p+'-run.c')).write_text(s)
 s=(old/f'build-{p}.py').read_text();(r/f'build-{p}.py').write_text(s)
 subprocess.run(['python3',f'build-{p}.py'],cwd=r,check=True)
