from pathlib import Path
import subprocess,os,re
r=Path(__file__).resolve().parent
base=r.parents[2]/'pentagon-nemoide/reference/Pentagon1024zp_CE_MX29F004T.BIN';rom=r.parent/'stage11/target.rom'
src=r.parent/'stage41/readback-results/readback.hdi'
d=r/'results';d.mkdir()
cases=[('rename-preview',1,1,'games',0,'a6',None),('rename',1,1,'games',1,'a5',('name',1,b'games ')),('remove-middle',2,1,'delete',1,'ea',None),('remove-pad',2,0,'delete',1,'ea',None),('rename-duplicate',1,1,'isdos',1,'ea',None),('remove-preview',2,2,'delete',0,'a6',None),('remove-last',2,2,'delete',1,'a5',('erase',2,b'\0'*16))]
for name,mode,slot,label,confirm,status,patch in cases:
 p=d/(name+'.hdi');subprocess.run(['cp','--sparse=always',str(src),str(p)],check=True)
 env={**os.environ,'LAB42_WRITE':'YES','COMMON_PAYLOAD':str(r.parent/'stage24/common.bin'),'MODE':str(mode),'SLOT':str(slot)}
 q=subprocess.run([str(r/'manager-run'),str(base),str(rom),str(p),str(r/'manager.bin'),'3','0','256',label,str(confirm),*(['32'] if patch else [])],cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=140)
 log=q.stdout.decode();(d/(name+'.log')).write_text(log)
 assert q.returncode==0 and f'status={status}' in log and 'NON_BITMAP_DIFF=0' in log,(name,log)
 assert re.findall(r'^WRITE LBA=(\d+)$',log,re.M)==(['32'] if patch else [])
 with src.open('rb') as f,p.open('rb') as g:
  offset=0
  while data:=f.read(1024*1024):
   expected=bytearray(data)
   if patch and offset==0:
    kind,i,b=patch;pos=33*512+i*16+(10 if kind=='name' else 0);expected[pos:pos+len(b)]=b
   assert g.read(len(data))==expected,(name,offset)
   offset+=len(data)
 p.unlink()
 print('PASS',name,status,flush=True)
