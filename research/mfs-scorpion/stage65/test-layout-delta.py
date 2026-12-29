"""Lab65 grows only ROM1 FF allocation, not restored live ROM2 ranges."""
from pathlib import Path
from itertools import groupby
import json,sys,hashlib
base=Path(sys.argv[1]).read_bytes()
old,new=[json.loads(Path(f).read_text()) for f in sys.argv[2:4]]
assert all(hashlib.sha256(base).hexdigest()==d['base_sha256'] for d in (old,new))
def occupied(d):return {i for r in d['patches'] for i in range(r['offset'],r['offset']+r['length'])}
a,b=map(occupied,(old,new))
assert a<=b
assert {i for i in a if i//16384==2}=={i for i in b if i//16384==2}
assert b-a==set(range(0x49be,0x49fc))|set(range(0x4b10,0x4b17))|set(range(0x7c1d,0x7c30))|set(range(0x7ce6,0x7cf7))
assert all(i//16384==1 and base[i]==255 for i in b-a)
def ranges(s):
    return [(f'{v[0]//16384}:#{v[0]&16383:04X}–#{v[-1]&16383:04X}',len(v)) for _,g in groupby(enumerate(sorted(s)),lambda x:x[1]-x[0]) if (v:=[i for _,i in g])]
print(f'Lab65 added FF only: {ranges(b-a)}\nROM2 allocation identical; total increase {len(b-a)} bytes\nROM1/ROM2 occupied: {[(sum(i//16384==n for i in a),sum(i//16384==n for i in b)) for n in (1,2)]}')
