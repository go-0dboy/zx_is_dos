from pathlib import Path
import tempfile,hashlib,subprocess,os,re,json,struct,concurrent.futures
r=Path(__file__).resolve().parent
rom=r.parent/'stage11/target.rom'
base=r.parents[2]/'pentagon-nemoide/reference/Pentagon1024zp_CE_MX29F004T.BIN'
assert base.exists(),base
refs=json.loads((r.parent/'stage37/geometries.json').read_text())+json.loads((r/'geometries.json').read_text())
for c in [512,980]:
 p=r.parent/f'stage36/ref-{c}/blank.hdi'
 with p.open('rb') as f:f.seek(512); m=f.read(512)
 refs.append(dict(geometry=[c,16,32],entry=m[446:462].hex()))
cases=[]
for ref in refs:
 c,h,s=ref['geometry']; cap=c*h*s
 entry=bytes([0,0,s,0,0x53,0,(cap-1)&254,((cap-1)>>8)&255])+struct.pack('<II',s,(cap-s)&~2047)
 assert entry.hex()==ref['entry'],ref
 m=bytearray(512);m[446:462]=entry;m[510:]=b'\x55\xaa'
 cases.append((f'{c}-{h}-{s}',c,h,s,True,None,'a5',bytes(m)))
cases += [(n,64,16,32,confirm,dirty,status,None) for n,confirm,dirty,status in [('preflight',False,None,'a6'),('dirty-mbr',True,0,'ec'),('dirty-service2',True,2,'ec'),('dirty-service58',True,58,'ec'),('dirty-root',True,32,'ec'),('dirty-root2',True,33,'ec')]]
cases += [('tiny',2,16,32,True,None,'e3',None),('unsupported',64,16,17,True,None,'e3',None)]
out=r/'results';out.mkdir()
def run(x):
 name,c,h,s,confirm,dirty,status,m=x;cap=c*h*s
 with tempfile.TemporaryDirectory(dir=r,prefix='clone-') as d:
  p=Path(d)/'blank.hdi';hdr=struct.pack('<8I',0,0,512,cap*512,512,s,h,c).ljust(512,b'\0')
  with p.open('xb') as f:
   f.write(hdr);f.truncate(512+cap*512)
   if dirty is not None:f.seek((dirty+1)*512);f.write(b'KEEP!')
  args=[str(r/'init-run'),str(base),str(rom),str(p),str(r/'init.bin'),'0','0','0','init',str(int(confirm))]+(['0'] if m else [])
  q=subprocess.run(args,cwd=r,env={**os.environ,'LAB38_WRITE':'YES','COMMON_PAYLOAD':str(r.parent/'stage24/common.bin')},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=120)
  log=q.stdout.decode();(out/(name+'.log')).write_text(log)
  assert q.returncode==0 and f'status={status}' in log and 'NON_BITMAP_DIFF=0' in log, (name,log)
  writes=re.findall(r'^WRITE LBA=(\d+)$',log,re.M)
  assert writes==(['0'] if m else []),(name,writes)
  with p.open('rb') as f:
   assert f.read(512)==hdr
   lba=0
   while b:=f.read(1024*1024):
    expect=bytearray(len(b))
    if m and lba==0:expect[:512]=m
    if dirty is not None and lba<=dirty<lba+len(b)//512:
     j=(dirty-lba)*512;expect[j:j+5]=b'KEEP!'
    assert b==expect,(name,lba)
    lba+=len(b)//512
  print('PASS',name,status,flush=True)
  return dict(case=name,status=status,writes=writes,full_image_match=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e:
 results=list(e.map(run,cases))
(out/'results.json').write_text(json.dumps(results,indent=2)+'\n')
