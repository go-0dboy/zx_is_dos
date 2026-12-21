from pathlib import Path
import hashlib,json
def diff(a,b):
 out=[];l=-1
 with a.open('rb') as f,b.open('rb') as g:
  while True:
   x,y=f.read(512*1024),g.read(512*1024);assert len(x)==len(y)
   if not x:break
   if x!=y:out.extend(l+i//512 for i in range(0,len(x),512) if x[i:i+512]!=y[i:i+512])
   l+=len(x)//512
 return out
a,b,c,d=map(Path,['aligned.hdi','interrupted.hdi','interrupted-cat.hdi','recovered-format.hdi'])
fmt=Path('format-test2.hdi')
assert diff(a,b)==[40960,40961] and diff(b,c)==[] and diff(fmt,d)==[] and diff(b,d)==[40961]
logs=Path('interrupted.log').read_text();assert 'INJECT STOP BEFORE WRITE 14 LBA=40961' in logs and 'exit=94' in logs
assert 'COMMAND CAT D:' in Path('interrupted-cat.log').read_text() and 'F=44 WRITE=0' in Path('interrupted-cat.log').read_text()
assert 'WRITE=14 READ=113' in Path('recover-format.log').read_text()
with b.open('rb') as f,fmt.open('rb') as g:
 f.seek((40961+1)*512);g.seek((40961+1)*512);u,v=f.read(512),g.read(512)
 result={'interrupted_sha256':hashlib.file_digest(b.open('rb'),'sha256').hexdigest(),'interrupted_changes':[40960,40961],'interruption_diff_from_complete_LBA40961_offsets':[i for i in range(512) if u[i]!=v[i]],'interrupted_cat_returned_carry_0':True,'interrupted_cat_changed_sectors':[],'recovery_diff_from_interrupted':[40961],'recovered_matches_complete_full_image':True}
 print(json.dumps(result,indent=2));Path('evidence/recovery.json').write_text(json.dumps(result,indent=2))
