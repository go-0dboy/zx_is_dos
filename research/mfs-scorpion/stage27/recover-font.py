"""Decode original ROM4 packed font at #0573 following routine #0B2F.
Keep bytes local; verify against live original ProfROM glyph capture if available.
"""
from pathlib import Path
import hashlib,json
r=Path(__file__).resolve().parent
raw=(r.parent/'stage25/private/ProfRomZS256_v4n.rom').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='307e1099f34a8ad32bb21dc396d03070e7f2b4b67dbb7c9d24b91801992c6d45'
rom=raw[4*16384:5*16384]
# Original initializer: HL=#0573, DE=#F7C0, CALL #0B2F.
assert rom[0x517:0x520].hex()=='21730511c0f7cd2f0b'
p=0x573;acc=0x80;out=bytearray();offset=-1
def byte():
    global p
    assert p<0x983,hex(p)
    v=rom[p];p+=1;return v
def bit():
    global acc
    carry=acc>>7;acc=(acc<<1)&255
    if not acc:
        v=byte();acc=((v<<1)|carry)&255;carry=v>>7
    return carry
def elias(bc,backtrack=False):
    if backtrack:bc=((bc<<1)|bit())&65535
    while not bit():
        bc=((bc<<1)|bit())&65535
    return bc
def literals():
    n=elias(1);assert len(out)+n<=0x840
    out.extend(byte() for _ in range(n))
def copy(n):
    assert 0<n<=0x840-len(out) and -len(out)<=offset<0,(n,offset,len(out))
    for _ in range(n):out.append(out[offset])
while True:
    literals()
    new=bit()
    while True:
        if new:
            bc=elias((offset&0xff00)|0xfe)
            high=(bc+1)&255
            if high==0:break
            low=byte()
            offset=((0x80|(high>>1))<<8|((high&1)<<7)|(low>>1))-65536
            length=1 if low&1 else elias(1,True)
            length+=1
        else:length=elias(1)
        copy(length)
        new=bit()
        if not new:break
    if new and high==0:break
print('decoded',len(out),'packed range',hex(0x573),hex(p),'sha',hashlib.sha256(out).hexdigest())
capture=(r/'native/glyphs.bin').read_bytes()
assert len(capture)==64000
f=capture[13952:16000]
assert len(out)==len(f),(len(out),len(f))
d=[i for i,(a,b) in enumerate(zip(out,f)) if a!=b]
print('mismatch bytes',len(d),'first',d[:20])
assert not d
(r/'private/font.bin').write_bytes(out)
(r/'font-recovery.json').write_text(json.dumps({'rom_bank':4,'source_start':0x573,'source_end_exclusive':p,'decoder_start':0xb2f,'decoded_bytes':len(out),'decoded_sha256':hashlib.sha256(out).hexdigest(),'live_font_sha256':hashlib.sha256(f).hexdigest(),'mismatch_bytes':len(d)},indent=2)+'\n')
