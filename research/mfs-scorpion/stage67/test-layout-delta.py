"""Lab67 relocates the ROM2 copy table into the exclusive retired Calculator body."""
from pathlib import Path
import json,sys,hashlib,struct
base=Path(sys.argv[1]).read_bytes()
old,new=[json.loads(Path(f).read_text()) for f in sys.argv[2:4]]
sha=lambda b:hashlib.sha256(b).hexdigest()
assert all(sha(base)==d['base_sha256'] for d in(old,new))
def occupied(d):return {i for r in d['patches'] for i in range(r['offset'],r['offset']+r['length'])}
a,b=map(occupied,(old,new))
released=set(range(0xaa00,0xaa07))|set(range(0xaa1a,0xaa25))|set(range(0xae40,0xae63))
added=set(range(0xa888,0xa8b0))|set(range(0x4b1b,0x4b20))|set(range(0x49f9,0x4a01))
assert a-b==released and b-a==added and len(released)==len(added)==53
assert all(base[i]==255 for i in added if i//16384==1)
for key in ('payload_bytes','loader_rom1_bytes','loader_rom2_bytes','segments','original_segments','staging','bank6_grouped_zero_bytes','grouped_zero_bytes'):assert old[key]==new[key],key
print('ROM2 #2A00–#2A06, #2A1A–#2A24, #2E40–#2E62 restored (53 bytes)')
print('ROM2 #2888–#28AF retired Calculator only (40 bytes), ROM1 FF #0B1B–#0B1F and #09F9–#0A00 (13 bytes)')
print('ROM1/ROM2 occupied:',[(sum(i//16384==n for i in a),sum(i//16384==n for i in b)) for n in (1,2)])
assert len(sys.argv)==6
prev,cand=map(lambda p:Path(p).read_bytes(),sys.argv[4:6])
assert len(prev)==len(cand)==len(base)
assert sha(prev)==old['candidate_sha256'] and sha(cand)==new['candidate_sha256']
assert all(cand[i]==base[i] for i in range(len(base)) if i not in b)
union=a|b
assert all(prev[i]==cand[i] for i in range(len(base)) if i not in union)
assert all(cand[i]==base[i] for i in released)
assert cand[0xa8b0:0xa8be]==base[0xa8b0:0xa8be] # shared entry #28B1 intact
def payload(d,rom):
    return b''.join(rom[x['offset']:x['offset']+x['length']] for x in d['patches'] if x['kind']=='payload')
assert payload(old,prev)==payload(new,cand)
table=b''.join(struct.pack('<HH',x['address'],x['length']) for x in new['patches'] if x['kind']=='payload' and x['bank']==2)
assert len(table)==40 and cand[0xa888:0xa8b0]==table
# Runtime RAM schedule is relocated from #295D to #2935, with every byte intact.
assert prev[0xa95d:0xa990]==cand[0xa935:0xa968]
print('Packed payload, RAM decoder schedule, all 19 decoded resources exactly unchanged')
print('New 10-entry copy table matches layout; shared Calculator/exit tail exact; all other original bytes preserved')
