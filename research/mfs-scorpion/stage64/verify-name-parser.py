"""Compare 28 paired direct calls; allow only model interrupt timing variation."""
from pathlib import Path
import re,sys
a,b=[Path(p).read_text().splitlines() for p in sys.argv[1:3]]
assert len(a)==len(b)==28
assert all('name=' in x for x in a+b)
assert [re.sub(r' steps=\d+ T=\d+','',x) for x in a]==[re.sub(r' steps=\d+ T=\d+','',x) for x in b]
old=Path(sys.argv[3]).read_text()
assert old=='Lab63 conflict ROM2 #1393\n'
print('Previous Lab63: '+old,end='')
print('PASS 28 cases; identical result, registers, flags, pointers, name bytes; timing differed in',sum(x!=y for x,y in zip(a,b)),'cases')
print('\n'.join(b))
