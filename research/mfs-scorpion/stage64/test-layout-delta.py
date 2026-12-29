"""A Lab64 tradeoff: restore live ROM2 parser using previously tested FF bytes."""
from pathlib import Path
from itertools import groupby
import json,sys,hashlib
base=Path(sys.argv[1]).read_bytes()
def occupied(d):return {i for r in d['patches'] for i in range(r['offset'],r['offset']+r['length'])}
old,new,earlier=[json.loads(Path(f).read_text()) for f in sys.argv[2:5]]
assert all(hashlib.sha256(base).hexdigest()==d['base_sha256'] for d in (old,new,earlier))
a,b,c=map(occupied,(old,new,earlier))
def ranges(s):
    return [(f'{v[0]//16384}:#{v[0]&16383:04X}–#{v[-1]&16383:04X}',len(v)) for _,g in groupby(enumerate(sorted(s)),lambda x:x[1]-x[0]) if (v:=[i for _,i in g])]
assert b<=c
assert a-b==set(range(0x9385,0x93be))
assert b-a==set(range(0x4b0a,0x4b10))|set(range(0x7cad,0x7ce6))|{0xa98f}
assert all(base[i]==255 for i in b-a if i//16384==1)
print(f'Lab63 restored: {ranges(a-b)}\nLab63 reused: {ranges(b-a)}\nNo bytes outside Lab62 allocation. ROM1/ROM2 occupied: {[(sum(i//16384==n for i in a),sum(i//16384==n for i in b)) for n in (1,2)]}')
