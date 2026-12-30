"""Offline recovery of exact interrupted two-sector mutations. New files only."""
from pathlib import Path
import struct,sys,shutil

def check(ok,reason):
 if not ok: raise ValueError(reason)
def read_root(before):
 check(before.is_file() and before.suffix.lower()=='.hdi','HDI only')
 with before.open('rb') as f:
  header=f.read(512); m=f.read(512)
  check(len(m)==512 and m[510:]==b'\x55\xaa' and m[450]==83 and not any(m[462:510]),'single primary MFS required')
  start,size=struct.unpack_from('<II',m,454)
  check(start in (32,63) and (start+size+1)*512<=before.stat().st_size and struct.unpack_from('<I',header,8)[0]==512,'geometry')
  offset=(start+1)*512;f.seek(offset);root=f.read(1024)
 check(len(root)==1024 and root[1008:]==bytes(14)+b'T\xaa','root signature or reserved bytes')
 rows=[];end=start+2
 for i in range(63):
  row=root[16*i:16*i+16]
  if not any(row):continue
  pos=int.from_bytes(row[1:5],'little');length=int.from_bytes(row[6:10],'little')
  check(i==len(rows) and row[0] in (1,3,4,131) and end<=pos and length and pos+length<=start+size,'invalid descriptor')
  end=pos+length;rows.append(row)
 return offset,root,rows
def plan(before,slot):
 offset,root,rows=read_root(before)
 check(len(rows)>32 and 0<=slot<32 and rows[slot][0] in (1,3) and int.from_bytes(rows[slot][1:5],'little')>=1024,'protected or unrelated slot')
 rows.pop(slot)
 return offset,root,b''.join(rows).ljust(1022,b'\0')+b'T\xaa'
def exact_recovery(before,broken,out,offset,intermediate,target):
 check(broken.is_file() and broken.suffix.lower()=='.hdi' and out.suffix.lower()=='.hdi','HDI only')
 with before.open('rb') as f,broken.open('rb') as g:
  while block:=f.read(1048576):
   if f.tell()==len(block):block=block[:offset]+intermediate+block[offset+1024:]
   check(g.read(len(block))==block,'not the exact interrupted state')
  check(not g.read(1),'image length')
  f.seek(0)
  with out.open('xb') as h:
   shutil.copyfileobj(f,h);h.seek(offset);h.write(target)
def recover(before,broken,out,slot):
 offset,root,target=plan(before,slot)
 exact_recovery(before,broken,out,offset,target[:512]+root[512:],target)
def recover_insert(before,broken,out):
 offset,root,rows=read_root(before)
 check(32<=len(rows)<=62,'not a cross-sector insertion preimage')
 # Inserting any first-sector row has the same second-sector precommit.
 # Roll back: first sector was never changed, no new descriptor was published.
 intermediate=root[:512]+root[496:992]+root[1008:]
 check(intermediate[496:512]==intermediate[512:528],'missing boundary duplicate')
 exact_recovery(before,broken,out,offset,intermediate,root)
if __name__=='__main__':
 if len(sys.argv)!=5:sys.exit('recover.py BEFORE.hdi INTERRUPTED.hdi NEW.hdi SLOT_FROM_ZERO|insert')
 if sys.argv[4]=='insert':recover_insert(*map(Path,sys.argv[1:4]))
 else:recover(*map(Path,sys.argv[1:4]),int(sys.argv[4]))
