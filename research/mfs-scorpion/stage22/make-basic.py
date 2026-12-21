"""Tokenized edit-line fixtures; the actual ROM parser executes them after ENTER."""
from pathlib import Path
r=Path(__file__).resolve().parent
lines=[b'\xf5 2+3', b'\xf1 a=7*6', b'\xf5 "LAB22=";a',
 b'10 \xeb i=1 \xcc 3', b'20 \xf5 i*i', b'30 \xf3 i',
 b'\xf0', b'\xf7', b'\xf5 1/0', b'\xf5 "RECOVERY"']
data=b''.join(bytes([len(x)])+x for x in lines)
p=r/'basic-lines.bin'
if p.exists():assert p.read_bytes()==data
else:
 with p.open('xb') as f:f.write(data)
