"""ROM2 physical-page audit. Direct linear candidates are not a control-flow proof."""
from pathlib import Path
import re,json
r=Path(__file__).resolve().parent
rom=(r/'../stage11/target.rom').read_bytes()[0x8000:0xc000]
lines=(r/'../stage21/bank2.dis').read_text().splitlines()
branches=[(int(k[1],16),int(k[3],16),s) for s in lines if (k:=re.fullmatch(r'([0-9a-f]{4}) (call|jp) (?:[a-z]+,)?#([0-9A-Fa-f]{4})',s))]
results={}
for label,meta_path,region_key,count in [('Lab21','../stage21/placement.json','regions',3),('packed','packed-placement.json','regions',1),('split','split-placement.json','regions',2)]:
 meta=json.loads((r/meta_path).read_text());regions=meta[region_key][:count]
 def inside(a):return any(l<=a<h for l,h in regions)
 refs=[s for a,b,s in branches if not inside(a) and inside(b)]
 vec=[]
 for a in range(0x11b,0x12d,3):
  assert rom[a]==0xc3;target=int.from_bytes(rom[a+1:a+3],'little')
  vec.append({'entry':hex(a),'target':hex(target),'target_replaced':inside(target)})
 bridge=[]
 for a,t in [(0x99+1,0x6d8),(0x9f,0x7ca)]:
  assert rom[a:a+3]==b'\x21'+t.to_bytes(2,'little')
  bridge.append({'source':hex(a),'copied_cpu_address':hex(0x5b00+a-0x6b),'target':hex(t),'target_replaced':inside(t)})
 results[label]={'regions':regions,'direct_candidates':refs,'count':len(refs),'vectors':vec,'embedded_RAM_bridge':bridge}
assert [results[x]['count'] for x in ('Lab21','packed','split')]==[22,11,8]
assert [sum(v['target_replaced'] for v in results[x]['vectors']) for x in ('Lab21','packed','split')]==[6,2,1]
# Union of observed original-ROM2 reads in normal retained paths, plus separate synthetic-vector test.
# Coverage is supporting evidence only. Not every ROM mode or CPU state was tested.
paths=list((r/'../stage19/baseline2').glob('*/rom-coverage.bin'))+list((r/'../stage21/tests-attempt1/baseline').glob('*/rom-coverage.bin'))+[r/'tests/base/basic/rom-coverage.bin',r/'tests/base/ramdisk/rom-coverage.bin',r/'tests-split/base/vectors_11e/rom-coverage.bin']
union=bytearray(16384)
for p in paths:
 b=p.read_bytes();assert len(b)==65536
 for j,x in enumerate(b[32768:49152]):union[j]|=x
gaps=[];start=None
for i,x in enumerate(union+b'\x01'):
 if not x and start is None:start=i
 if x and start is not None:
  if i-start>=256:
   refs=[s for a,b,s in branches if not start<=a<i and start<=b<i]
   gaps.append({'start':hex(start),'end_inclusive':hex(i-1),'bytes':i-start,'direct_candidates':len(refs),'intersects_Lab19_window':start<0x1700 and i>0x600})
  start=None
report={'layouts':results,'coverage_files':len(paths),'observed_rom2_read_bytes':sum(bool(x) for x in union),'gaps_at_least_256':gaps,'warning':'Not safe/free: linear disassembly can decode data, indirect/relative transfers not exhausted. No extra gap claimed or overwritten.'}
(r/'audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
