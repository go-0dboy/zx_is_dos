"""Decode the actual ZX bitmap against local ROM48 font; no screenshots published."""
from pathlib import Path
import json
r=Path(__file__).resolve().parent
rom=(r.parent/'stage11/target.rom').read_bytes()[3*16384:4*16384]
glyph={rom[0x3c00+i*8:0x3c08+i*8]:chr(i) for i in range(32,127)}
rows={}
for p in sorted((r/'results').glob('plan-*/browser.scr')):
 s=p.read_bytes();assert len(s)==6912
 lines=[''.join(glyph.get(bytes(s[row*32+col+256*i] for i in range(8)),'?') for col in range(32)).rstrip() for row in range(8)]
 assert not any('?' in line for line in lines)
 k=p.parent.name
 assert lines[0]=='NO MFS - LBA0 ALL ZERO' and lines[1]=='DISK MAY HOLD OTHER DATA'
 assert 'R RETRY  Q EXIT / READ ONLY' in lines
 if k in ('plan-tiny','plan-unsupported'):
  assert 'PLAN UNAVAILABLE' in lines
 else:
  assert lines[4]==('PLAN START: 0000003F' if k=='plan-63' else 'PLAN START: 00000020')
  assert lines[5]==('PLAN SIZE: 000F1000' if k=='plan-63' else 'PLAN SIZE: 0007A000')
  assert lines[6]==('META NOT EMPTY - STOP' if k.startswith('plan-dirty-') and k!='plan-dirty-later' else '4 META SECTORS ZERO ONLY')
 rows[k]=lines
assert len(rows)==9
(r/'screen-text.json').write_text(json.dumps(rows,indent=2)+'\n')
print('SCREEN_PASS',len(rows),'actual bitmap decodes')
