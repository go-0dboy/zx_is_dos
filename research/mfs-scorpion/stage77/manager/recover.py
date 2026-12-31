"""Offline recovery of exact interrupted two-sector mutations. New files only."""
from pathlib import Path
import struct,sys,os,tempfile

def check(ok,reason):
 if not ok: raise ValueError(reason)
def read_root(before):
 check(before.is_file() and before.suffix.lower()=='.hdi','HDI only')
 with before.open('rb') as f:
  header=f.read(512); m=f.read(512)
  check(len(m)==512 and m[510:]==b'\x55\xaa' and m[450]==83 and not any(m[462:510]),'single primary MFS required')
  start,size=struct.unpack_from('<II',m,454)
  off,dsize,bps,spt,heads,cyl=struct.unpack_from('<6I',header,8)
  check(off==512 and bps==512 and 1<=spt<=63 and 1<=heads<=16 and cyl>0 and dsize==spt*heads*cyl*512 and before.stat().st_size==off+dsize and start in (32,63) and size>=3 and start+size<=dsize//512,'geometry')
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
def atomic_recovery(before,broken,out,expected_patches,result_patches):
 """Compare and produce the result in a single streaming pass; publish without overwrite."""
 check(broken.is_file() and broken.suffix.lower()=='.hdi' and out.suffix.lower()=='.hdi','HDI only')
 def identity(f):
  s=os.fstat(f.fileno());return s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns
 def patch(block,pos,patches):
  data=bytearray(block)
  for off,new in patches.items():
   if pos<=off<pos+len(block):
    check(off+len(new)<=pos+len(block),'patch crosses chunk')
    data[off-pos:off-pos+len(new)]=new
  return data
 fd,name=tempfile.mkstemp(dir=out.parent,prefix='.'+out.name+'.',suffix='.partial')
 try:
  with os.fdopen(fd,'wb') as h,before.open('rb') as f,broken.open('rb') as g:
   stamp=(identity(f),identity(g))
   pos=0
   while block:=f.read(1048576):
    check(g.read(len(block))==patch(block,pos,expected_patches),'not the exact interrupted state')
    h.write(patch(block,pos,result_patches));pos+=len(block)
   check(not g.read(1) and stamp==(identity(f),identity(g)),'image length or source changed')
   h.flush();os.fsync(h.fileno())
  os.link(name,out) # atomic, fails if destination exists
  dirfd=os.open(out.parent,os.O_RDONLY)
  try:os.fsync(dirfd)
  finally:os.close(dirfd)
 finally:
  os.unlink(name)

def exact_recovery(before,broken,out,offset,intermediate,target):
 atomic_recovery(before,broken,out,{offset:intermediate},{offset:target})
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
def h_plan(before,slot,count):
 """Reconstruct only the unpublished H insertion from the exact backup."""
 offset,root,rows=read_root(before)
 check(32<=len(rows)<=62 and 1<=slot<32 and 1<=count<=63,'not an H crossing')
 def pos(row):return int.from_bytes(row[1:5],'little')
 def size(row):return int.from_bytes(row[6:10],'little')
 start=pos(rows[slot-1])+size(rows[slot-1]);length=2+1281*count
 check(start>=1024 and start+length<=pos(rows[slot]),'gap bounds')
 def child_record(i):
  return b'\x01'+struct.pack('<I',start+2+1281*i)+b'\0'+struct.pack('<I',1281)+f'Disk{i+1:02d}'.encode()
 child=b''.join(child_record(i) for i in range(count)).ljust(1020,b'\0')+b'TRT\xaa'
 child_offset=(start+1)*512
 with before.open('rb') as f:
  f.seek(child_offset);old=f.read(1024)
  check(len(old)==1024 and all(old[i:i+512] in (bytes(512),child[i:i+512]) for i in (0,512)),'noncanonical child preimage')
  remain=(length-2)*512
  while remain:
   block=f.read(min(remain,1048576));check(block and not any(block),'nonzero child payload')
   remain-=len(block)
 # Root second-sector precommit is independent of new parent's name.
 mid=root[496:992]+root[1008:]
 check(root[496:512]==mid[:16] and any(mid[:16]),'missing duplicate')
 return [(child_offset,old[:512],child[:512]),(child_offset+512,old[512:],child[512:]),(offset+512,root[512:],mid)]

def recover_h(before,broken,out,slot,count):
 """Roll back exact prefixes of H with root first sector still unpublished.
 Never try to repair torn sectors or an already published collection."""
 check(broken.is_file() and broken.suffix.lower()=='.hdi' and out.suffix.lower()=='.hdi','HDI only')
 plan=h_plan(before,slot,count)
 with broken.open('rb') as f:
  seen=[]
  for off,_,_ in plan:
   f.seek(off);seen.append(f.read(512))
 check(any(got!=old for got,(_,old,_) in zip(seen,plan)),'unchanged image')
 possible=[n for n in range(1,4) if all(got==(new if i<n else old) for i,(got,(_,old,new)) in enumerate(zip(seen,plan)))]
 check(possible,'not the exact interrupted H prefix')
 n=possible[0]
 # Compare the complete image, including the untouched first root sector and all data.
 patches={off:new for off,old,new in plan[:n]}
 atomic_recovery(before,broken,out,patches,{})

if __name__=='__main__':
 if len(sys.argv)==7 and sys.argv[4]=='h':
  recover_h(*map(Path,sys.argv[1:4]),int(sys.argv[5]),int(sys.argv[6]))
 elif len(sys.argv)==5:
  if sys.argv[4]=='insert':recover_insert(*map(Path,sys.argv[1:4]))
  else:recover(*map(Path,sys.argv[1:4]),int(sys.argv[4]))
 else:sys.exit('recover.py BEFORE.hdi INTERRUPTED.hdi NEW.hdi SLOT_FROM_ZERO|insert|h SLOT_FROM_ZERO COUNT')
