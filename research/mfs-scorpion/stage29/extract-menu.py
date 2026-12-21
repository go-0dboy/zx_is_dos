"""Relocate original ProfROM menu list/selection and printable dispatch, locally."""
from pathlib import Path
import json,hashlib,struct
r=Path(__file__).resolve().parent
raw=(r.parent/'stage25/private/ProfRomZS256_v4n.rom').read_bytes()
assert len(raw)==262144 and hashlib.sha256(raw).hexdigest()=='307e1099f34a8ad32bb21dc396d03070e7f2b4b67dbb7c9d24b91801992c6d45'
rom={b:raw[b*16384:(b+1)*16384] for b in (2,5,6)}
base=0xca00;bridge=0xc850
# The menu-open prefix ends before input/event dispatch.
sections=[(5,0x13d3,0x13dd),(5,0x14fd,0x1512),(5,0x1530,0x154c),(5,0x156c,0x158a),(5,0x1595,0x159e),(5,0x2b12,0x2b17),(5,0x28a8,0x28bc),(5,0x2bfc,0x2c15),(6,0x250a,0x2514),(6,0x23f3,0x2403),(6,0x2564,0x25ca),(2,0x35c3,0x35d8),(2,0x34ff,0x3510)]
state={'callback_pointer':0xe8a0,'row_base':0xe8a2,'row_end':0xe8a4,'saved_a':0xe8a6,'type':0xe8a7,'mask':0xe8a8,'callback_table':0xe8b0,'string':0xe8c0}
# Map RST20 inline text to a shared extracted inline printer; RST10 to the prior adapter.
expansions={(5,0x1534):(0xe7,1,(5,0x2bfc)),(5,0x1547):(0xf7,4,(2,0x34ff)),(5,0x2c10):(0xf7,4,(2,0x35c3)),(2,0x35d2):(0xd7,1,bridge),(2,0x350b):(0xd7,1,bridge)}
for p in (0x257a,0x258b,0x2593,0x25a5,0x25b0,0x25b7,0x25bc,0x25c4):expansions[(6,p)]=(0xe7,1,(5,0x2bfc))
assert rom[5][0x1547:0x154b].hex()=='f7ff3402' and rom[5][0x2c10:0x2c14].hex()=='f7c33502'
m={};code=bytearray();patches=[]
for b,a,z in sections:
    p=a
    while p<z:
        m[b,p]=base+len(code)
        if (b,p) in expansions:
            op,n,target=expansions[b,p];assert rom[b][p]==op
            code.extend(b'\xcd\x00\x00');p+=n
        else:
            code.append(rom[b][p]);p+=1
    if (b,a)==(5,0x13d3):
        checkpoint=base+len(code)
        code.append(0x76) # stop before original input RST30; observer never executes it
    if (b,a)==(6,0x250a):
        trap=base+len(code)
        code.append(0x76) # type other than MFS not implemented
def relocation_target(key):
    return m[key] if isinstance(key,tuple) else key
def patchword(b,p,op,old,new):
    target=relocation_target(new)
    assert rom[b][p:p+3]==bytes([op,old&255,old>>8]),(b,hex(p))
    i=m[b,p]-base;code[i+1:i+3]=target.to_bytes(2,'little')
    patches.append(dict(bank=b,source=p,old=old,new=target,kind='word'))
def patchrel(b,p,old):
    op=rom[b][p];assert op in (0x10,0x18,0x20,0x28,0x30,0x38)
    assert p+2+int.from_bytes(rom[b][p+1:p+2],'little',signed=True)==old,(b,hex(p),hex(old),hex(p+2+int.from_bytes(rom[b][p+1:p+2],'little',signed=True)))
    target=m[b,old];i=m[b,p]-base;d=target-m[b,p]-2
    assert -128<=d<=127
    code[i+1]=d&255;patches.append(dict(bank=b,source=p,old=old,new=target,kind='relative'))
for (b,p),(op,n,t) in expansions.items():
    i=m[b,p]-base;target=relocation_target(t)
    code[i+1:i+3]=target.to_bytes(2,'little')
    patches.append(dict(bank=b,source=p,old=op,new=target,kind='rst-call'))
for b,p,op,old,new in [
    (5,0x13d3,0xcd,0x14fd,(5,0x14fd)),(5,0x13d6,0x21,0x13d6,(5,0x13d6)),(5,0x13da,0xcd,0x156c,(5,0x156c)),
    (5,0x1505,0xcd,0x1530,(5,0x1530)),(5,0x1508,0xcd,0x157e,(5,0x157e)),
    (5,0x1536,0xcd,0x1595,(5,0x1595)),(5,0x153a,0x2a,0xdd89,state['row_end']),(5,0x1543,0xcd,0x28a8,(5,0x28a8)),
    (5,0x1576,0xcd,0x1530,(5,0x1530)),(5,0x1595,0x2a,0xea01,state['row_base']),(5,0x159b,0xc3,0x2b12,(5,0x2b12)),
    (5,0x28ad,0x2a,0xe9ff,state['callback_pointer']),(5,0x28b0,0xcd,0x2b12,(5,0x2b12)),(5,0x28b8,0x3a,0xdda7,state['saved_a']),
    (5,0x2bfd,0xcd,0x2c02,(5,0x2c02)),(5,0x2c04,0x11,0xdc6b,state['string']),
    (6,0x250a,0x3a,0xf67d,state['type']),(6,0x250f,0xda,0x25ca,trap),(6,0x23f3,0x3a,0xf68c,state['mask']),(6,0x2564,0xcd,0x23f3,(6,0x23f3)),
    (2,0x35c9,0x21,0xdc6b,state['string'])]:
    patchword(b,p,op,old,new)
for b,p,t in [(5,0x150b,0x1505),(5,0x1540,0x1547),(5,0x2c0c,0x2c07),(6,0x2512,0x2564),(6,0x23fa,0x23f8),(6,0x23fd,0x23f8),(6,0x2568,0x2593),(6,0x256c,0x25a5),(6,0x256e,0x25bc),(6,0x2572,0x25c4),(6,0x2574,0x25bc),(6,0x2578,0x258b),(6,0x25ae,0x25b7),(2,0x35d3,0x35cc),(2,0x350c,0x350b)]:patchrel(b,p,t)
# Derive the original selection mask from the captured row IDs and original bit order.
# The source routine counts set bits from bit 7 to bit 0; capture reports final HL.
capture=(r/'native/lines.bin').read_bytes()
assert len(capture)==5*16288
ids=[struct.unpack_from('<24I',capture,i*16288)[19] for i in range(4)]
masks=[n for n in range(256) if [i for i in range(8) if n&(128>>i)]==ids]
assert len(masks)==1 and ids==[0,3,4,6]
mask=masks[0]
assert base+len(code)<=0xd000
(r/'private/menu.bin').write_bytes(code)
placement={'source_ranges':sections,'source_bytes':sum(z-a for b,a,z in sections),'ram_start':base,'ram_bytes':len(code),'entry':m[5,0x13d3],'checkpoint':checkpoint,'draw_line':m[5,0x1530],'line_return':m[5,0x1508],'highlight':m[5,0x156c],'callback':m[6,0x250a],'loop_address':m[5,0x13d6],'state':state,'derived_mask':mask,'row_ids':ids,'sha256':hashlib.sha256(code).hexdigest(),'patches':patches}
(r/'placement.json').write_text(json.dumps(placement,indent=2)+'\n')
defs={'MENU':base,'MENU_LEN':len(code),'CHECK':checkpoint,'LINE_START':m[5,0x1530],'LINE_RETURN':m[5,0x1508],'HIGHLIGHT':m[5,0x156c],'CALLBACK':m[6,0x250a],'LOOP_ADDRESS':m[5,0x13d6],'MASK_VALUE':mask,'BRIDGE':bridge,'BRIDGE_LEN':16,**{k.upper():v for k,v in state.items()}}
(r/'placement.h').write_text('\n'.join(f'#define {k} 0x{v:x}' for k,v in defs.items())+'\n')
print('source bytes',placement['source_bytes'],'relocated bytes',len(code),'mask',hex(mask),'row ids',ids,'checkpoint',hex(checkpoint))
