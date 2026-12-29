"""Small deterministic streams covering literal, overlapping and repeated matches."""
import random,tempfile,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'manager'))
from pack_dp import build_encoder,pack_dp,best_pack
from zxpack import unpack
from pack_opt import pack_opt
r=random.Random(0x62)
cases=[b'A',b'AB',b'AA',b'ABA',b'\0'*1024,bytes(range(256))*3,b'abcabcabdabcabcabd'*40]
for size in (2,3,7,31,127,128,255,256,1024):
    for alphabet in (2,8,256):
        cases.append(bytes(r.randrange(alphabet) for _ in range(size)))
with tempfile.TemporaryDirectory() as tmp:
    exe=build_encoder(tmp)
    beam=build_encoder(tmp,"pack-beam.cpp")
    for raw in cases:
        got=pack_dp(raw,exe)
        assert unpack(got,len(raw))==raw and pack_dp(raw,exe)==got
        got_beam=pack_dp(raw,beam)
        assert unpack(got_beam,len(raw))==raw and pack_dp(raw,beam)==got_beam
        best=best_pack(raw,exe,beam)
        assert len(best)<=len(got)
        assert len(best)<=len(pack_opt(raw)[0]) and unpack(best,len(raw))==raw
print(f'PASS {len(cases)} deterministic streams; exact unpack, no size regression against Lab62 packer')
