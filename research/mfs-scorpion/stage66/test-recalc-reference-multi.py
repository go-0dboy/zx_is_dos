"""Observed ProfROM Recalc across multiple containers and inactive children, synthetic HDI only."""
from pathlib import Path
import concurrent.futures,hashlib,json,os,re,struct,subprocess,sys,tempfile
r=Path(sys.argv[1]).resolve();rom=r/'private/ProfRomZS256_v4n.rom';src=r/'ref-init/blank.hdi'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(rom)=='307e1099f34a8ad32bb21dc396d03070e7f2b4b67dbb7c9d24b91801992c6d45'
assert sha(src)=='ad7dbba983a707ed164f0a846bbdd0fda274a295b2ff59ca908d40be20672abd'
exe=Path(__file__).resolve().parent/'private/reference-recalc'
def rec(t,start,n,name):return bytes([t])+struct.pack('<I',start)+b'\0'+struct.pack('<I',n)+name.encode().ljust(6,b' ')
def table(records,marker):return b''.join(records).ljust(1024-len(marker),b'\0')+marker
pad=rec(4,34,990,'pad');trd=rec(1,1024,2564,'trd');trd2=rec(1,4096,1283,'trd2')
root=table([pad,trd,trd2],b'T\xaa');a=rec(1,1026,1281,'Disk01');b=rec(1,2307,1281,'Disk02')
good=table([a,b],b'TRT\xaa');good2=table([rec(1,4098,1281,'Disk03')],b'TRT\xaa')
bad=good[:-4]+bytes(4);deleted=table([bytes([0])+a[1:],b],b'TRT\xaa')
overlap=table([a,rec(1,2306,1281,'Disk02')],b'TRT\xaa')
cases=[('two-valid',root,good,good2,True),('first-bad-signature',root,bad,good2,True),('second-bad-signature',root,good,good2[:-4]+bytes(4),True),('inactive-child',root,deleted,good2,True),('overlap-child',root,overlap,good2,True),('cancel-two-valid',root,good,good2,False)]
keys='E.~.h,p,E,v,E,.,v,v,v,E,.,'
with tempfile.TemporaryDirectory(prefix='mfs-recalc66-ref-') as tmp:
    def run(item):
        name,root,child,child2,confirm=item;d=Path(tmp)/name;d.mkdir();p=d/'clone.hdi'
        subprocess.run(['cp','--sparse=always',src,p],check=True)
        with p.open('r+b') as f:
            for lba,data in ((32,root),(1024,child),(4096,child2)):
                f.seek((lba+1)*512);f.write(data)
        before=sha(p);orig=d/'before.hdi';subprocess.run(['cp','--sparse=always',p,orig],check=True)
        with (d/'run.log').open('w') as o,(d/'ata.log').open('w') as e:
            q=subprocess.run([str(exe),'scorp-keys',str(rom),'0','3000000','screen.ppm',str(p),'0',keys+('y,E,.' if confirm else 'n,E,.')],cwd=d,env={**os.environ,'SC25_MENU':'1','SCORP_NEMO':'1'},stdout=o,stderr=e,timeout=180)
        assert q.returncode in (0,86),(name,q.returncode)
        log=(d/'ata.log').read_text();events=[dict(op=op,lba=int(a),count=int(b),phase=int(c)) for op,a,b,c in re.findall(r'SC25 ATA (READ|WRITE) lba=(\d+) count=(\d+) phase=(\d+)',log)]
        after=sha(p);changed=[]
        with orig.open('rb') as a,p.open('rb') as b:
            off=0
            while x:=a.read(1048576):
                y=b.read(len(x));assert len(x)==len(y)
                if x!=y:
                    for i in range(0,len(x),512):
                        if x[i:i+512]!=y[i:i+512]:changed.append((off+i)//512-1)
                off+=len(x)
            assert not b.read(1)
        assert (not changed)==(before==after)
        return dict(case=name,confirmed=confirm,exit=q.returncode,full_hdi_identical=before==after,changed_lbas=changed,phase26=[x for x in events if x['phase']==26],writes=[x for x in events if x['op']=='WRITE'],before_sha256=before,after_sha256=after)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(run,cases))
assert sha(src)=='ad7dbba983a707ed164f0a846bbdd0fda274a295b2ff59ca908d40be20672abd'
expected=[
 ([32,33,32,33,1024,1025,4096,4097,0],[32,33,1024,1025,4096,4097]),
 ([32,33,32,33,1024,1025,0],[32,33]),
 ([32,33,32,33,1024,1025,4096,4097,0],[32,33,1024,1025]),
 ([32,33,32,33,1024,1025,4096,4097,0],[32,33,1024,1025,4096,4097]),
 ([32,33,32,33,1024,1025,4096,4097,0],[32,33,1024,1025,4096,4097]),
 ([0],[]),
]
for result,(reads,writes) in zip(results,expected):
    assert result['exit']==0 and result['full_hdi_identical'] and not result['changed_lbas'],result
    assert [e['lba'] for e in result['phase26'] if e['op']=='READ']==reads,result
    assert [e['lba'] for e in result['phase26'] if e['op']=='WRITE']==writes,result
print(json.dumps(dict(cases=results),indent=2))
