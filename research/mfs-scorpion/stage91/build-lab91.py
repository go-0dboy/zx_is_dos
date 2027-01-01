"""Private ROM diagnostic plus relocatable guest validation module."""
from pathlib import Path
import sys,runpy,hashlib,json,re
r=Path(__file__).resolve().parent
prev=runpy.run_path(str(r.parent/'stage86/build-lab86.py'))
asm=prev['assemble'];sha=lambda b:hashlib.sha256(b).hexdigest()
def req(ok,msg):
    if not ok:raise ValueError(msg)
src,out,guest=map(Path,sys.argv[1:4]); org=int(sys.argv[4],0) if len(sys.argv)>4 else 0xa000
req(len({src.resolve(),out.resolve(),guest.resolve()})==3,'base/ROM/guest paths must be distinct')
raw=src.read_bytes();req(sha(raw)=='31010a5b42e9b5a8f309bc1f2f593e5e1bcc7e4790d00bef20ffa3e44d6fb7a1','wrong Lab89 raw')
b=bytearray(raw);base=0x4000
old,_=asm((r.parent/'stage90/transport.asm').read_text(),0xaf7)
new,_=asm((r/'transport.asm').read_text(),0xaf7)
req(len(new)<=0xe00-0xaf7,'transport space')
req(raw[base+0xaf7:base+0xaf7+len(new)]==old+b'\xff'*(len(new)-len(old)),'occupied')
b[base+0xaf7:base+0xaf7+len(new)]=new
req(b[:base]==raw[:base] and b[base+16384:]==raw[base+16384:],'other banks')
req(b[base+0x288c:base+0x28d8]==raw[base+0x288c:base+0x28d8],'TRDOS table')
# Build guest. Each state field is addressed relative to IY=workspace+512.
# Original Lab87 sources are ported explicitly; no static RAM location.
fields={'mount_names':0,'mount_lba':12,'chosen_start':16,'chosen_end':20,'range_lo':24,'range_hi':28,
 'span_start':32,'span_len':36,'span_end':40,'scan_ptr':44,'remaining':46,'found':47,'empty_seen':48,'entry_type':49,'scan_mode':50,'table_lba':51,'buf_ptr':55,'capacity':57}
def offset(s):
 a,*rest=s.split('+');return fields[a]+(int(rest[0]) if rest else 0)
R={'b':0,'c':1,'d':2,'e':3,'h':4,'l':5,'a':7};pair={'hl':('l','h'),'de':('e','d'),'bc':('c','b')}
def load(reg,f):
    o=offset(f)
    if reg in pair:return '\n'.join(load(v,f+'+'+str(i) if '+' not in f and i else f.split('+')[0]+'+'+str(o-fields[f.split('+')[0]]+i)) for i,v in enumerate(pair[reg]))
    return f'db $fd,${0x46+8*R[reg]:02x},{o}'
def store(f,reg):
    o=offset(f)
    if reg in pair:return '\n'.join(store(f.split('+')[0]+'+'+str(o-fields[f.split('+')[0]]+i),v) for i,v in enumerate(pair[reg]))
    return f'db $fd,${0x70+R[reg]:02x},{o}'
def addr(reg,f):
    o=offset(f)
    # Preserve other registers, AF and carry; ADD HL changes flags (preserve AF).
    core=f'push af\nld a,{o}\ncall context_{reg}\npop af'
    if reg in ('hl','de'):return core
    raise ValueError(reg)
def isfield(s):return s.split('+')[0] in fields
def lower(s):
    out=[]
    for l in s.splitlines():
        t=l.split(';')[0].strip()
        m=re.fullmatch(r'ld (\w+),\(([^)]+)\)',t)
        if m and isfield(m[2]):out.append(load(m[1],m[2]));continue
        m=re.fullmatch(r'ld \(([^)]+)\),(\w+)',t)
        if m and isfield(m[1]):out.append(store(m[1],m[2]));continue
        m=re.fullmatch(r'ld (\w+),([\w+]+)',t)
        if m and isfield(m[2]):out.append(addr(m[1],m[2]));continue
        # Relocating and expanding instructions can push old JR out of range.
        if t.startswith('jr '): l=l.replace('jr ','jp ',1)
        out.append(l)
    return '\n'.join(out)
# Lab89 select runs from guest RAM, not ROM; keep its exact field checks.
select=(r.parent/'stage89/select.asm').read_text().replace('org $3a00','').replace('call $0af7','call ata_read').replace('ld bc,$38b9','ld bc,crc_table')
# Outer entry already validated the exact same workspace, drive and a larger
# stack margin. Selector is now private; no other caller enters it.
begin=select.index('    cp 4\n'); end=select.index('read_sector:',begin)
select=select[:begin]+select[end:]
# Generate the exact same MOA byte pairs with the original polynomial, no stored table.
old_crc='    ld l,a\n    ld h,0\n    ld bc,crc_table\n    add hl,bc\n    ld a,(hl)\n    xor d\n    ld e,a\n    inc hl\n    ld d,(hl)'
new_crc='    call crc_pair\n    ld a,l\n    xor d\n    ld e,a\n    ld d,h'
req(old_crc in select,'CRC source mismatch')
select=select.replace(old_crc,new_crc)
# Rename local labels to avoid conflicts with live tree validator.
names=re.findall(r'^(\w+):',select,re.M)
for n in names:select=re.sub(r'\b'+n+r'\b','sel_'+n,select)
srcs=[(r/'entry.asm').read_text(),select,(r/'validate.asm').read_text(),(r/'scan.asm').read_text(),(r.parent/'stage87/bounds.asm').read_text(),(r/'table.asm').read_text(),(r.parent/'stage87/scan-helpers.asm').read_text().replace('ld hl,remaining\n    dec (hl)','db $fd,$35,46')]
s=lower('\n'.join(srcs))+'\n'+(r/'compact.asm').read_text()+'\n'
original=prev['crc_table']()
words=[int.from_bytes(original[i:i+2],'little') for i in range(0,len(original),2)]
def word(n):
    x=n^(n>>4)
    return ((x<<12)^(x<<5)^x)&65535
req(all(word(n)==words[n] for n in range(129)),'MOA word equivalence')
rebuilt=b''.join(word(n).to_bytes(2,'little') for n in range(129))
req(all(rebuilt[i:i+2]==original[i:i+2] for i in range(256)),'MOA pair equivalence')
s+='module_end:\n'
# Safely relax absolute jumps to relative where every branch still assembles.
# Only local labels, never ROM gate addresses.
lines=s.splitlines()
for i,line in enumerate(lines):
    if re.fullmatch(r'\s*jp (?:(?:nz|z|nc|c),)?[a-z_][a-z_0-9]*',line.strip()):
        trial=lines.copy();trial[i]=line.replace('jp ','jr ',1)
        try:asm('\n'.join(trial),org)
        except AssertionError:continue
        lines=trial
s='\n'.join(lines)+'\n'
code,labels=asm(s,org)
req(org>=0x4000 and org+len(code)<=0x10000,'code range')
out.write_bytes(b);guest.write_bytes(code)
(r/'expanded.asm').write_text(s)
print(json.dumps({'rom':sha(b),'guest':sha(code),'origin':org,'bytes':len(code),'transport':len(new),'entry':labels['entry'],'workspace':576,'fields':fields},indent=2))
