"""Generate bounded Z80 navigation and window save/restore for the Lab31 harness."""
from pathlib import Path
import struct
r=Path(__file__).resolve().parent
base=0xcd00
out=bytearray()
labels={};fix=[]
def mark(k): labels[k]=base+len(out)
def ins(xs): out.extend(bytes.fromhex(xs))
def absop(op,k):
    ins(op)
    if isinstance(k,str):
        fix.append((len(out),k,False));out.extend(b'\0\0')
    else:out.extend(struct.pack('<H',k))
def jr(op,k):
    ins(op);fix.append((len(out),k,True));out.append(0)
mark('start')
ins('f5 af');absop('cd','snapshot');ins('f1');absop('c3',0xc900)
mark('enter')
ins('33 33') # Discard Lab29's one synthetic saved #CA03 continuation.
mark('wait_release')
absop('01',0xfefe);ins('ed78 cb47');jr('28','wait_release')
absop('01',0xeffe);ins('ed78 e618 fe18');jr('20','wait_release')
absop('01',0x7ffe);ins('ed78 cb47');jr('28','wait_release')
mark('poll')
absop('01',0xfefe);ins('ed78 cb47');jr('20','poll')
absop('01',0x7ffe);ins('ed78 cb47');jr('28','escape')
absop('01',0xeffe);ins('ed78 e618 fe08');jr('28','down')
ins('fe10');jr('28','up');ins('b7');jr('28','wait_release');jr('18','poll') # Allow CAPS held before direction.
mark('up')
absop('cd',0xca20) # Redraw old row unhighlighted using the original code.
ins('dd7e00 b7');jr('20','dec')
ins('dd7e04 3d dd7700');jr('18','highlight')
mark('dec')
ins('dd3500');jr('18','highlight')
mark('down')
absop('cd',0xca20)
ins('dd7e00 3c ddbe04');jr('38','set_row')
ins('af')
mark('set_row')
ins('dd7700')
mark('highlight')
absop('cd',0xca3d);jr('18','wait_release')
mark('escape')
ins('3e01');absop('cd','snapshot')
mark('closed')
ins('c9') # Return to the harness continuation, not a hard-coded address.
mark('parent')
ins('76')
# Mode 0: save 54 physical chunks of 16 bytes; mode 1: restore them.
# No full-screen substitute, and no writes outside the rectangle on exit.
mark('snapshot')
ins('f5 c5 d5 e5');absop('21','rect');absop('11',0xd000)
mark('copy')
ins('4e 23 46 23 cb78');jr('20','done')
ins('e5 60 69 011000 b7');jr('28','save')
ins('eb edb0 eb');jr('18','next')
mark('save')
ins('edb0')
mark('next')
ins('e1');jr('18','copy')
mark('done')
ins('e1 d1 c1 f1 c9')
mark('rect')
rect=[0x4808+page*256+row*32 for page in range(8) for row in range(6)]
rect += [0x5908+row*32 for row in range(6)]
assert len(rect)==54 and len(set(rect))==54
for addr in rect+[0xffff]:out.extend(struct.pack('<H',addr))
for p,k,relative in fix:
    if relative:out[p:p+1]=struct.pack('b',labels[k]-(base+p+1))
    else:out[p:p+2]=struct.pack('<H',labels[k])
assert base+len(out)<0xd000
(r/'nav.bin').write_bytes(out)
(r/'nav.h').write_text('#pragma once\n'+''.join(
    f'#define NAV_{k.upper()} 0x{v:04x}\n' for k,v in labels.items())+
    f'#define NAV_LEN {len(out)}\n#define NAV_BUFFER 0xd000\n#define NAV_BUFFER_LEN {len(rect)*16}\n')
print(f'NAV bytes={len(out)} buffer={len(rect)*16} start=0x{base:04x}, closed=0x{labels["closed"]:04x}')
