"""Extend the existing append-only creator to bootstrap the wholly zero root."""
from pathlib import Path
import inspect,runpy,subprocess
r=Path(__file__).resolve().parent
s=(r.parent/'stage24/creator.asm').read_text()
s=s.replace('    ld (armed),a\n    ld hl,0','    ld (armed),a\n    ld (fresh),a\n    ld hl,0',1)
needle='    jp nz,error_collection\n    ; Root table:'
assert s.count(needle)==1
s=s.replace(needle,'''    jr z,root_ready
    ; A completely zero root is the original ProfROM state after MBR creation.
    ld hl,$4800
    ld bc,1024
fresh_check:
    ld a,(hl)
    or a
    jp nz,error_collection
    inc hl
    dec bc
    ld a,b
    or c
    jr nz,fresh_check
    ; Use the observed original PAD policy: reserve from root+2 to LBA1024.
    ld hl,(root_lba+2)
    ld a,h
    or l
    jp nz,error_bounds
    ld hl,(root_lba)
    ld a,l
    cp 32
    jr z,fresh_supported
    cp 63
    jp nz,error_bounds
fresh_supported:
    inc hl
    inc hl
    ld ($4801),hl
    ex de,hl
    ld hl,1024
    or a
    sbc hl,de
    ld ($4806),hl
    ld a,4
    ld ($4800),a
    ld hl,pad_name
    ld de,$480a
    ld bc,6
    ldir
    ld hl,$aa54
    ld ($4bfe),hl
    ld a,1
    ld (fresh),a
root_ready:
    ; Root table:''')
needle='publish_root:\n    ; Single changed root sector:'
assert s.count(needle)==1
s=s.replace(needle,'''publish_root:
    ; In a new root, publish the marker sector before the descriptor sector.
    ; Interrupted initialization leaves an invalid root and requires inspection.
    ld a,(fresh)
    or a
    jr z,normal_publish
    ld hl,(root_lba)
    inc hl
    ld de,0
    ld bc,$4a00
    call write_verified
normal_publish:
    ; Single changed root sector:''')
s=s.replace('local_end:\n','fresh:\n    db 0\npad_name:\n    db 112,97,100,32,32,32\nlocal_end:\n')
ns=runpy.run_path(str(r.parent/'stage18/assembler.py'))
a=inspect.getsource(ns['assemble']).replace("elif op=='djnz':b(0x10,n(x)-(origin+len(out)+2))","""elif op in ('jr','djnz'):
    disp=n(y)-(origin+len(out)+2)
    assert not phase or -128<=disp<=127,(line,disp)
    b(0x10 if op=='djnz' else 0x18 if len(a)==1 else 0x20+8*CC[x],disp)""")
exec(a,ns)
code,syms=ns['assemble'](s,0x4000)
assert syms['local_end']<=0x4700
assert code[0x1400:]==(r.parent/'stage24/common.bin').read_bytes()
(r/'creator.asm').write_text(s)
(r/'creator.bin').write_bytes(code[:syms['local_end']-0x4000])
s=(r.parent/'stage38/init-run.c').read_text().replace('plan[3],writes[3]','plan[4],writes[4]').replace('argc<=13','argc<=14').replace('LAB38_WRITE','LAB39_WRITE')
(r/'creator-run.c').write_text(s)
root=r.parent/'stage4';src=root/'Xpeccy-0.6.20260820/src/libxpeccy'
subprocess.run(['gcc','-std=gnu99','-O1','-DWORDS_LITTLE_ENDIAN','-DHAVEZLIB','-I'+str(src),'-I'+str(src.parent),'-I'+str(r.parent/'stage16'),'-c',str(r/'creator-run.c'),'-o',str(r/'creator-run.o')],check=True)
subprocess.run(['gcc','-o',str(r/'creator-run'),str(r/'creator-run.o'),*[str(p) for p in (root/'headless/obj').glob('*.o') if p.name!='run.c.o'],'-lm','-ldl','-lz'],check=True)
print('creator bytes',len((r/'creator.bin').read_bytes()))
