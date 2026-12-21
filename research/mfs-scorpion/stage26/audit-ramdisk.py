"""Decode original Pentagon ROM1 D RAM disk paging; no image writes."""
from pathlib import Path
import hashlib,json
r=Path(__file__).resolve().parent
raw=(r.parent/'stage11/target.rom').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93'
rom=raw[0x4000:0x8000]
assert rom[0x355e:0x35b8].hex()=='f3cd0f367a2f0fe6fe4f0600dde5dd218a37dd0901fd7fdd7e00ed79dd2301fd7fdd7e00ed797a07070707e63083f6c0571e003ace5ca72001eb010001edb016003a815c5f218a371901fd7f7eed79237e01fd7fed79dde1fbc9'
assert rom[0x35fa:0x3602].hex()=='21f0093e16c3551f'
assert rom[0x1f55:0x1f69].hex()=='32085e220a5e3e0132075e3e10320c5e210f5e11'
table=rom[0x378a:0x388a]
assert len(table)==256 and table[::2]==table[1::2]
def ror(n):return (n>>1)|((n&1)<<7)
def map_track(t):
    i=ror(t^255)&254;p=table[i];bank=(p&7)|((p&0xe0)>>2)
    addr=(0xc0|(((t<<4)|(t>>4))&0x30))<<8
    return dict(track=t,table_index=i,paging=p,bank=bank,sector0_address=addr)
tracks=[map_track(t) for t in range(256)]
standard=tracks[:160]
banks=sorted({x['bank'] for x in standard})
assert len(banks)==40 and 6 not in banks and 8 in banks
out={'source_bank':1,'table_address':0x378a,'read_write_address':0x355e,'format_free_sectors':0x9f0,'format_type':0x16,'geometry_assumption_tracks':160,'banks_for_tracks_0_159':banks,'bank8_tracks':[x['track'] for x in tracks if x['bank']==8],'bank6_tracks':[x['track'] for x in tracks if x['bank']==6],'track124':tracks[124],'track228':tracks[228],'track_table':tracks}
(r/'ramdisk-audit.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='track_table'},indent=2))
