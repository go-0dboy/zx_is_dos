from pathlib import Path
import subprocess,os,struct,hashlib,json,re
r=Path(__file__).resolve().parent
base=r.parents[2]/'pentagon-nemoide/reference/Pentagon1024zp_CE_MX29F004T.BIN';rom=r.parent/'stage11/target.rom'
d=r/'results';d.mkdir()
p=d/'fresh.hdi'
cap=980*16*32;hdr=struct.pack('<8I',0,0,512,cap*512,512,32,16,980).ljust(512,b'\0')
with p.open('xb') as f:f.write(hdr);f.truncate(512+cap*512)
def run(exe,code,typ,count,size,name,confirm,expected,status,patches):
 env={**os.environ,'LAB38_WRITE':'YES','LAB39_WRITE':'YES','COMMON_PAYLOAD':str(r.parent/'stage24/common.bin')}
 q=subprocess.run([str(exe),str(base),str(rom),str(p),str(code),str(typ),str(count),str(size),name,str(confirm),*map(str,expected)],cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=140)
 log=q.stdout.decode();(d/(name+'-'+str(confirm)+'.log')).write_text(log)
 assert q.returncode==0 and f'status={status}' in log and 'NON_BITMAP_DIFF=0' in log,(name,log)
 assert [int(x) for x in re.findall(r'^WRITE LBA=(\d+)$',log,re.M)]==expected
 image.update(patches)
 with p.open('rb') as f:
  assert f.read(512)==hdr
  lba=0
  while b:=f.read(1024*1024):
   want=bytearray(len(b))
   for k,v in image.items():
    if lba<=k<lba+len(b)//512:
     j=(k-lba)*512;want[j:j+512]=v
   assert b==want,(name,lba)
   lba+=len(b)//512
 print('PASS',name,status,expected,flush=True)
def record(t,start,length,name):return bytes([t])+struct.pack('<I',start)+b'\0'+struct.pack('<I',length)+name.encode().ljust(6,b' ')
image={}
with (r.parent/'stage36/ref-980/blank.hdi').open('rb') as f:f.seek(512);m=f.read(512)
run(r.parent/'stage38/init-run',r.parent/'stage38/init.bin',0,0,0,'init',1,[0],'a5',{0:m})
creator=r/'creator-run';code=r/'creator.bin'
run(creator,code,1,1,0,'trd',0,[],'a6',{})
root=bytearray(512);root[:16]=record(4,34,990,'pad');root[16:32]=record(1,1024,1283,'trd')
child=bytearray(512);child[:16]=record(1,1026,1281,'Disk01')
tail=bytes(508)+b'TRT\xaa';marker=bytes(510)+b'T\xaa'
run(creator,code,1,1,0,'trd',1,[1024,1025,33,32],'a5',{1024:bytes(child),1025:tail,33:marker,32:bytes(root)})
root[32:48]=record(3,2307,512,'isdos')
run(creator,code,3,0,256,'isdos',1,[32],'a5',{32:bytes(root)})
run(creator,code,3,0,256,'isdos',0,[],'ea',{})
print('PASS fresh MBR -> collection -> iS-DOS descriptor; full image match',flush=True)
