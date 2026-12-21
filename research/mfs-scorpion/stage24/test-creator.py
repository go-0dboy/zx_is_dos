"""Only the three relocation-specific cases; ordinary disposable HDI clones."""
from pathlib import Path
import tempfile,hashlib,subprocess,os,re,json,struct
r=Path(__file__).resolve().parent
base=r.parent/'stage11/boot.hdi'
rom=r.parent/'stage11/target.rom'
original=r.parent.parent/'project_sources/01-Pentagon1024zp_CE_MX29F004T.BIN'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
inputs={base:'826d7531ece0ee1aec37da954416587ae9e6be7c45cfa2ea16ce630b3432d137',rom:'5fb12872060f5caddfeeaf826f1d7842d8b6ffcfc825854165673b337f9dbc93',original:'96609d723d3518bbaa79267a568599c886ff96692042c0711dc8f55532b2fc97'}
assert all(sha(p)==h for p,h in inputs.items())
def off(lba):return (lba+1)*512
def descriptor(t,start,length,name):
    return bytes([t])+struct.pack('<I',start)+b'\0'+struct.pack('<I',length)+name.encode().ljust(6,b' ')
def sector(p,lba):
    with p.open('rb') as f:f.seek(off(lba));return f.read(512)
def root_patch(table,slot,t,start,length,name):
    b=bytearray(table);b[slot*16:(slot+1)*16]=descriptor(t,start,length,name)
    n=slot//32
    return (32+n,bytes(b[n*512:(n+1)*512]))
root=sector(base,32)+sector(base,33)
assert root[3*16:4*16]==bytes(16)
child=bytearray(1024)
for i in range(2):child[i*16:(i+1)*16]=descriptor(1,35846+i*1281,1281,f'Disk{i+1:02d}')
child[-4:]=b'TRT\xaa'
collection=[(35844,bytes(child[:512])),(35845,bytes(child[512:])),root_patch(root,3,1,35844,2564,'lab23')]
# Identical synthetic second-sector layout pattern previously exercised by Lab16.
t=bytearray(root)
for i in range(3,32):t[i*16:(i+1)*16]=descriptor(4,35844+i-3,1,f'f{i:02d}')
second=[root_patch(t,32,3,35873,512,'second')]
cases=[
    ('preflight',None,1,2,0,'lab23',0,'a6',[],0),
    ('collection',None,1,2,0,'lab23',1,'a5',collection,3),
    ('second_sector_isdos',bytes(t[:512]),3,0,256,'second',1,'a5',second,1)]
def compare(before,after,patches):
    with before.open('rb') as f, after.open('rb') as g:
        for lba,data in sorted(patches):
            pos=off(lba)
            while f.tell()<pos:
                n=min(pos-f.tell(),1024*1024);assert f.read(n)==g.read(n)
            assert g.read(512)==data;f.seek(512,1)
        while True:
            a=f.read(1024*1024);b=g.read(1024*1024);assert a==b
            if not a:break
out=r/'creator-tests';out.mkdir(exist_ok=False)
results={}
for name,edit,typ,count,size,label,confirm,status,patches,verified in cases:
    with tempfile.TemporaryDirectory(prefix='clone-',dir=r) as tmp:
        d=Path(tmp);before=d/'before.hdi';after=d/'after.hdi'
        subprocess.run(['cp','--sparse=always',str(base),str(before)],check=True)
        if edit:
            with before.open('r+b') as f:f.seek(off(32));f.write(edit)
        subprocess.run(['cp','--sparse=always',str(before),str(after)],check=True)
        schedule=[x[0] for x in patches]
        p=subprocess.run([str(r/'creator-run'),str(original),str(rom),str(after),str(r/'creator.bin'),str(typ),str(count),str(size),label,str(confirm),*map(str,schedule)],cwd=r,env={'PATH':os.environ['PATH'],'LAB24_WRITE':'YES','COMMON_PAYLOAD':str(r/'common.bin'),'LC_ALL':'C'},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=140)
        s=p.stdout.decode();(out/(name+'.log')).write_text(s)
        print(name,p.returncode,s[-420:],flush=True)
        assert p.returncode==0 and f'status={status}' in s and f'VERIFIED_WRITES={verified} ' in s and 'NON_BITMAP_DIFF=0' in s
        assert [int(x) for x in re.findall(r'^WRITE LBA=(\d+)$',s,re.M)]==schedule
        compare(before,after,patches)
        results[name]={'status':status,'verified':verified,'schedule':schedule,'before':sha(before),'after':sha(after),'expected_sectors':{str(k):v.hex() for k,v in patches},'non_bitmap_diff':0}
assert all(sha(p)==h for p,h in inputs.items())
(out/'results.json').write_text(json.dumps({'cases':results,'inputs_unchanged':True},indent=2)+'\n')
print('PASS 3/3, full HDI comparison, original inputs unchanged')
