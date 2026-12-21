"""Management overlay, conserve previous validation and single-sector verified publication.
Input #4716=1 rename / 2 remove last descriptor without wiping it; #4717 root slot.
"""
from pathlib import Path
import inspect,runpy,subprocess
r=Path(__file__).resolve().parent
s=(r.parent/'stage39/creator.asm').read_text()
needle='    ld a,(empty_seen)\n    or a\n    jp z,error_full'
assert s.count(needle)==1
s=s.replace(needle,'''    ld a,($4716)
    or a
    jp nz,manage
'''+needle)
needle='publish_root:\n'
assert s.count(needle)==1
s=s.replace(needle,'''manage:
    ; Only already initialized root; never touch PAD or active SYSTEM.
    ld a,(fresh)
    or a
    jp nz,error_selection
    ld a,($4717)
    cp 63
    jp nc,error_selection
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld de,$4800
    add hl,de
    ld (new_ptr),hl
    ld a,(hl)
    cp 1
    jr z,manage_type_ok
    cp 3
    jp nz,error_selection
manage_type_ok:
    ld a,($4716)
    cp 1
    jr z,manage_validate
    cp 2
    jp nz,error_selection
    ; Removing a non-last record would make a hole and violate the current
    ; append-only allocator. Preserve payload; never silently reclaim it.
    ld de,16
    add hl,de
    ld a,(hl)
    or a
    jp nz,error_selection
manage_validate:
    ld a,($4704)
    cp $59
    jp nz,preflight_only
    ld (armed),a
    ld hl,(new_ptr)
    ld a,($4716)
    cp 2
    jr z,manage_remove
    ld de,10
    add hl,de
    ex de,hl
    ld hl,$4710
    ld bc,6
    ldir
    jr publish_root
manage_remove:
    ld b,16
manage_clear:
    ld (hl),0
    inc hl
    djnz manage_clear
publish_root:
''')
# Existing create collection must jump over the new management routine.
needle='    ld bc,$4e00\n    call write_verified\nmanage:'
assert s.count(needle)==1
s=s.replace(needle,'    ld bc,$4e00\n    call write_verified\n    jp publish_root\nmanage:')
ns=runpy.run_path(str(r.parent/'stage18/assembler.py'))
a=inspect.getsource(ns['assemble']).replace("elif op=='djnz':b(0x10,n(x)-(origin+len(out)+2))","""elif op in ('jr','djnz'):
    disp=n(y)-(origin+len(out)+2)
    assert not phase or -128<=disp<=127,(line,disp)
    b(0x10 if op=='djnz' else 0x18 if len(a)==1 else 0x20+8*CC[x],disp)""")
exec(a,ns)
code,syms=ns['assemble'](s,0x4000)
assert syms['local_end']<=0x4700
(r/'manager.asm').write_text(s);(r/'manager.bin').write_bytes(code[:syms['local_end']-0x4000])
s=(r.parent/'stage39/creator-run.c').read_text().replace('LAB39_WRITE','LAB42_WRITE')
s=s.replace('c->cpu->flgHALT=0;cpu_set_pc', 'memWr(c->mem,0x4716,getenv("MODE")?atoi(getenv("MODE")):0);memWr(c->mem,0x4717,getenv("SLOT")?atoi(getenv("SLOT")):0);c->cpu->flgHALT=0;cpu_set_pc')
(r/'manager-run.c').write_text(s)
root=r.parent/'stage4';src=root/'Xpeccy-0.6.20260820/src/libxpeccy'
subprocess.run(['gcc','-std=gnu99','-O1','-DWORDS_LITTLE_ENDIAN','-DHAVEZLIB','-I'+str(src),'-I'+str(src.parent),'-I'+str(r.parent/'stage16'),'-c',str(r/'manager-run.c'),'-o',str(r/'manager-run.o')],check=True)
subprocess.run(['gcc','-o',str(r/'manager-run'),str(r/'manager-run.o'),*[str(p) for p in (root/'headless/obj').glob('*.o') if p.name!='run.c.o'],'-lm','-ldl','-lz'],check=True)
print('manager bytes',len((r/'manager.bin').read_bytes()))
