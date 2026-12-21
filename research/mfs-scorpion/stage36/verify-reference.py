"""Decode the two stages of original MFS creation, and verify all nonzero LBAs."""
from pathlib import Path
import struct,re,json
r=Path(__file__).resolve().parent
result={}
for key,cy,has_local in [('ref-512',512,False),('ref-980',980,False),('ref-first',980,True)]:
 d=r/key; disk=d/'blank.hdi'
 log=(d/'ata.log').read_text()
 writes=[(int(lba),int(n),int(phase)) for lba,n,phase in re.findall(r'^SC25 ATA WRITE lba=(\d+) count=(\d+) phase=(\d+)$',log,re.M)]
 assert all(n==1 for _,n,_ in writes)
 assert [a for a,n,t in writes if t!=0]==([0,32,33] if has_local else [0])
 assert {a for a,n,t in writes if t==0}=={2,58}
 observed={}
 with disk.open('rb') as f:
    h=f.read(512)
    assert h[:32]==struct.pack('<8I',0,0,512,cy*16*32*512,512,32,16,cy)
    assert disk.stat().st_size==512+cy*16*32*512
    lba=0
    while block:=f.read(1024*1024):
      if block.strip(b'\0'):
        for i in range(0,len(block),512):
          b=block[i:i+512]
          if b.strip(b'\0'):observed[lba+i//512]=b
      lba+=len(block)//512
 assert sorted(observed)==([0,2,32,33,58] if has_local else [0,2,58])
 mbr=observed[0]
 typ=mbr[450];start,length=struct.unpack_from('<II',mbr,454)
 assert mbr[510:]==b'\x55\xaa' and typ==0x53 and start==32
 assert (cy*16*32-start)-length ==2016,(cy,length)
 entry={'cylinders':cy,'capacity':cy*16*32,'mbr_type':f'{typ:02x}','mfs_start_lba':start,'mfs_length_sectors':length,
  'unused_tail_sectors':cy*16*32-start-length,'startup_write_lbas':sorted({a for a,n,t in writes if t==0}),
  'user_action_write_lbas':[a for a,n,t in writes if t!=0],
  'nonzero_lbas':sorted(observed),'has_local_table_marker':has_local}
 if has_local:
  s=observed[32];a=observed[33]
  assert a[510:]==b'\x54\xaa'
  lba=struct.unpack_from('<I',s,1)[0];n=struct.unpack_from('<I',s,6)[0]
  assert s[0]==4 and s[10:16]==b'pad   ' and (lba,n)==(34,990)
  entry['reference_first_descriptor']={'type':'04 (BAD, experiment only)','lba':lba,'sectors':n,'name':'pad'}
 result[key]=entry
(r/'original-creation.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
