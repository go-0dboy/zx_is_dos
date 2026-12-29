"""Check the intentional Calculator replacement and same-bank direct entry candidates."""
from pathlib import Path
import hashlib,sys,re
base=Path(sys.argv[1]).read_bytes();dis=Path(sys.argv[2]).read_text().splitlines()
assert hashlib.sha256(base).hexdigest()=='88db98f1e1261e41697c4489e97e094a69d66a67b934caa79aa62e921be59f18'
rom=base[0x8000:0xc000]
assert rom[0x2744:0x2754]==bytes.fromhex('05003128011628026c2803852804471b')
assert rom[0x2885:0x28be]==bytes.fromhex('210deccbeecbe6cbb6cdbe28cd4d383e04320eec21000022495ccd2f1501000078cdf8293e0421cb2711d227320eec22eaf6ed53ecf6c30426')
lo,hi=0x2888,0x28b1
assert rom[0x2883:0x2885]==bytes.fromhex("182c")
assert 0x2885+rom[0x2884]==hi
abs_ops={0xc3,0xc2,0xca,0xd2,0xda,0xe2,0xea,0xf2,0xfa,0xcd,0xc4,0xcc,0xd4,0xdc,0xe4,0xec,0xf4,0xfc}
incoming=[(i,int.from_bytes(rom[i+1:i+3],'little')) for i in range(len(rom)-2) if rom[i] in abs_ops and not lo<=i<hi and lo<=int.from_bytes(rom[i+1:i+3],'little')<hi]
assert not incoming,incoming
jr=[]
for line in dis:
 m=re.match(r'^([0-9a-f]{4}) (?:jr|djnz) (?:\w+,)?#([0-9a-f]{4})$',line,re.I)
 if m:
  a,b=map(lambda x:int(x,16),m.groups())
  if not lo<=a<hi and lo<=b<hi:jr.append((a,b))
assert not jr,jr
print('ROM2 table #2744: item 3 -> #2885; exclusive retired body #2888–#28B0; shared tail #28B1–#28BD remains')
print('Confirmed JR #2883 -> #28B1 (shared entry); deliberately preserved')
print('No same-bank absolute CALL/JP opcode candidates (all byte offsets); no linear JR/DJNZ candidates to body')
print('Indirect and cross-bank reachability not proved; stock menu modes must pass runtime guards')
