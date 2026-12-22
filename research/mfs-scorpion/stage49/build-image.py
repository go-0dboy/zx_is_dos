"""Repack the verified Lab48 disk; retain all untouched machine-code chunks.
Use an explicitly version-pinned binary overlay patch because earlier generated UI symbols
were not retained in Git. Every old byte at a patch site is checked.
"""
from pathlib import Path
import struct,hashlib,ast,runpy,inspect,json,subprocess
r=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x).hexdigest()
base=(r.parent/'stage48/base.trd').read_bytes()
assert sha(base)=='931e1701cc1c949a12bf2cdedc406c9fed0471a65982123baedb084a79f95a21'
def w(n):return struct.pack('<H',n)
boot=base[4096:4096+7973];p=16;chunks=[]
assert boot[5:p]==bytes.fromhex('f301fd7f3e16ed7931f0bf')
while boot[p:p+3]!=bytes.fromhex('c300d6'):
 assert boot[p:p+4]==bytes.fromhex('2a535c11')
 off=int.from_bytes(boot[p+4:p+6],'little');assert boot[p+6:p+8]==bytes.fromhex('1911')
 addr=int.from_bytes(boot[p+8:p+10],'little');p+=10
 if boot[p:p+3]==bytes.fromhex('cd00c6'):
  p+=3;q=off;raw=bytearray()
  while t:=boot[q]:
   q+=1
   if t<128:raw.extend(boot[q:q+t]);q+=t
   else:
    d=((t&7)<<8)|boot[q];q+=1
    assert 0<d<=len(raw)
    for _ in range(((t>>3)&15)+3):raw.append(raw[-d])
  q+=1;packed=True
 else:
  assert boot[p]==1 and boot[p+3:p+5]==bytes.fromhex('edb0')
  n=int.from_bytes(boot[p+1:p+3],'little');p+=5;q=off+n;raw=boot[off:q];packed=False
 chunks.append([addr,bytes(raw),boot[off:q],packed])
 (r.parent/'stage48'/f'chunk-{addr:04x}.bin').write_bytes(raw)
subprocess.run(['python3',str(r/'build-gap.py')],check=True)
creator=(r/'creator.bin').read_bytes()
ui=bytearray(next(x[1] for x in chunks if x[0]==0xa800))
def patch(addr,old,new):
 i=addr-0xa800
 assert ui[i:i+len(old)]==old and len(old)==len(new),(hex(addr),ui[i:i+len(old)].hex())
 ui[i:i+len(old)]=new
# External helper is appended within existing fixed UI RAM range, no relocation.
origin=0xa800+len(ui)
asm=f"""org ${origin:04x}
clear_gap:
    xor a
    ld (ui_gap),a
    jp $8f29
pick_gap:
    cp 103
    jr nz,pick_normal
    ld a,1
    ld (ui_gap),a
    jp $a82d
pick_normal:
    cp 105
    jp z,$a82d
    jp $a813
invoke_gap:
    ld a,(ui_gap)
    ld ($4705),a
    or a
    jr z,invoke_done
    ld hl,$aa50
    ld de,$4718
    ld bc,8
    ldir
invoke_done:
    jp $4000
choose_confirmation:
    ld a,(ui_gap)
    or a
    ld hl,$aae4
    ret z
    ld hl,gap_warning
    ret
ui_gap:
    db 0
gap_warning:
    db """+','.join(str(v) for v in b'\rOLD DATA KEPT; NOT FORMATTED\rY CONFIRM / Q CANCEL\0')+'\n'
ns=runpy.run_path(str(r.parent/'stage18/assembler.py'))
a=inspect.getsource(ns['assemble']).replace("elif op=='djnz':b(0x10,n(x)-(origin+len(out)+2))","""elif op in ('jr','djnz'):
    disp=n(y)-(origin+len(out)+2)
    assert not phase or -128<=disp<=127,(line,disp)
    b(0x10 if op=='djnz' else 0x18 if len(a)==1 else 0x20+8*CC[x],disp)""")
exec(a,ns)
helper,labels=ns['assemble'](asm,origin)
def call(label):return b'\xcd'+w(labels[label])
def jump(label):return b'\xc3'+w(labels[label])
patch(0xa80a,bytes.fromhex('cd298f'),call('clear_gap'))
patch(0xa829,bytes.fromhex('fe6920e6'),jump('pick_gap')+b'\0')
patch(0xa8a3,w(1568),w(len(creator)))
patch(0xa8ca,bytes.fromhex('c30040'),jump('invoke_gap'))
patch(0xa926,bytes.fromhex('21e4aa'),call('choose_confirmation'))
old=b'LOCAL PARTITIONS\rT TRD I IS-DOS R RENAME\rD DELETE X CANCEL\r\0'
new=b'LOCAL PARTITIONS\rT TRD I ISDOS G GAP\rR REN D DELETE X EXIT\r\0'
patch(0xaa58,old,new.ljust(len(old),b'\0'))
ui+=helper
assert 0xa800+len(ui)<0xaf00
(r/'ui-helper.asm').write_text(asm)
(r/'ui-symbols.json').write_text(json.dumps(labels,indent=2))
# Prior optimal compressor; reuse original compressed bytes for all unchanged chunks.
q={};src=r.parent/'stage12/patch-rom.py'
exec(compile(ast.Module(body=[n for n in ast.parse(src.read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='pack'],type_ignores=[]),str(src),'exec'),q)
for x in chunks:
 if x[0] in (0xa000,0xa800):
  x[1]=creator if x[0]==0xa000 else bytes(ui)
  x[2]=b''.join(q['pack'](x[1]))+b'\0';x[3]=True
def copy(off,a,n,packed):
 return bytes.fromhex('2a535c11')+w(off)+bytes.fromhex('1911')+w(a)+(bytes.fromhex('cd00c6') if packed else b'\x01'+w(n)+bytes.fromhex('edb0'))
prefix=boot[5:16];suffix=bytes.fromhex('c300d6')
offset=5+len(prefix)+len(suffix)+sum(len(copy(0,a,len(raw),packed)) for a,b,raw,packed in chunks)
loader=bytearray(prefix);payload=bytearray();manifest=[]
for a,b,raw,packed in chunks:
 o=offset+len(payload);loader+=copy(o,a,len(raw),packed);payload+=raw
 manifest.append(dict(address=a,length=len(b),offset=o,stored_length=len(raw),packed=packed,sha256=sha(b)))
loader+=suffix;assert len(loader)+5==offset
def line(n,b):return struct.pack('>H',n)+w(len(b)+1)+b+b'\r'
end=4+int.from_bytes(boot[2:4],'little')
basic=line(0,b'\xea'+loader+payload)+boot[end:]
print('BASIC bytes',len(basic),'headroom',32767-24000-512-len(basic),'UI bytes',len(ui))
assert 24000+len(basic)+512<0x8000
rec=basic+b'\x80\xaa\x01\x00\x00';n=(len(rec)+255)//256
old_lba=48;module=base[old_lba*256:old_lba*256+3272];assert sha(module)=='76b86f95092e50d5bbea1ee93975098e5f06dd99d9b9fa9c6d744eda18f1c710'
disk=bytearray(655360);disk[:16]=b'boot    B'+w(len(basic))+w(len(basic))+bytes([n,0,1]);disk[4096:4096+len(rec)]=rec
s=16+n;m=(len(module)+255)//256
disk[16:32]=b'module  C'+w(0xb000)+w(len(module))+bytes([m,s%16,s//16])
disk[s*256:s*256+len(module)]=module
manifest.append(dict(address=0xb000,length=len(module),offset=s*256-4096,stored_length=len(module),packed=False,sha256=sha(module)))
s+=m;off=2048;disk[off:off+256]=base[off:off+256];disk[off+225:off+231]=bytes([s%16,s//16,0x16,2,(2560-s)&255,(2560-s)>>8])
(r/'MFS-Pentagon-Lab-49-gap.trd').write_bytes(disk)
meta=dict(sha256=sha(disk),basic_bytes=len(basic),boot_payload_bytes=len(payload),segments=manifest)
(r/'image.json').write_text(json.dumps(meta,indent=2)+'\n')
print(meta['sha256'])
