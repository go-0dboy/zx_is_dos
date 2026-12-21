"""Re-link Lab14/15 to bitmap RAM and page-0 buffers; do not modify sources."""
from pathlib import Path
import runpy,inspect,re,json,hashlib
r=Path(__file__).resolve().parent
ns=runpy.run_path(str(r.parent/'stage18/assembler.py'))
a=inspect.getsource(ns['assemble']).replace("elif op=='djnz':b(0x10,n(x)-(origin+len(out)+2))","""elif op in ('jr','djnz'):
    disp=n(y)-(origin+len(out)+2)
    assert not phase or -128<=disp<=127,(line,disp)
    b(0x10 if op=='djnz' else 0x18 if len(a)==1 else 0x20+8*CC[x],disp)""")
exec(a,ns)
meta={}
for stage,name in [(14,'reader'),(15,'writer')]:
 p=r.parent/f'stage{stage}'
 s=(p/'probe-linked.asm').read_text()
 # Only probe, not ATA port constants. Relocate distinct literal memory ranges.
 x=s.index('ata_identify:')
 main,driver=s[:x],s[x:]
 def addr(m):
  n=int(m[1],16)
  if n in (0xaa55,0xaa54):return m[0]
  if n==0x8000:return '$4000'
  if 0x9000<=n<=0x9010:return f'${n-0x4900:04x}'
  if 0x9200<=n<=0x95ff:return f'${n+0x4e00:04x}'
  if 0xa000<=n<=0xafff:return f'${n+0x2000:04x}'
  if n==0xb000:return '$d000'
  if 0xc000<=n<=0xcfff:return f'${n+0x1000:04x}'
  return m[0]
 main=re.sub(r'\$([0-9a-f]{4})\b',addr,main)
 main=main.replace('halt_loop:\n    halt\n    jp halt_loop','halt_loop:\n    jp $a803')
 # snapshot of selected root and virtual HDD record; comparison applies both before and after confirmation.
 needle='    call save_chosen\ntable_next:'
 assert main.count(needle)==1
 main=main.replace(needle,'''    ld hl,(scan_ptr)
    ld de,$4720
    ld a,(table_mode)
    or a
    jr z,copy_snapshot
    ld de,$4730
copy_snapshot:
    ld b,16
copy_match:
    ld a,(de)
    cp (hl)
    jp nz,invalid_table
    inc de
    inc hl
    djnz copy_match
    call save_chosen
table_next:''')
 # Prevent export onto loader disk label; normal image is never writable without explicit confirm.
 if stage==15:
  needle='    ld a,($d8e7)\n    cp $10\n    jp nz,error_fdd'
  assert main.count(needle)==1
  main=main.replace(needle,needle+'''
    ld hl,$d8f5
    ld de,boot_label
    ld b,8
boot_test:
    ld a,(de)
    cp (hl)
    jr nz,read_hdd_track
    inc hl
    inc de
    djnz boot_test
    jp error_fdd
boot_label:
    db 77,70,83,32,76,65,66,32
''')
 # boot_label data cannot be reached: branch to read_hdd_track on mismatch, error otherwise.
 main=main.replace('jr nz,table_loop','jp nz,table_loop').replace('jr z,table_next','jp z,table_next')
 # Labels in assembly driver are uppercase in source; existing assembler normalizes names.
 code,labels=ns['assemble'](main+driver,0x4000)
 assert len(code)<0x700,(name,len(code))
 (r/f'{name}.bin').write_bytes(code)
 (r/f'{name}.asm').write_text(main+driver)
 meta[name]=dict(bytes=len(code),sha256=hashlib.sha256(code).hexdigest())
print(meta)
(r/'copy-meta.json').write_text(json.dumps(meta,indent=2)+'\n')
