"""Actual guest Z80 execution. Stock Xpeccy capacity fixture explicitly enabled."""
from pathlib import Path
import os,sys,tempfile,subprocess,re,hashlib,concurrent.futures,runpy,struct
r=Path(__file__).resolve().parent
p=runpy.run_path(str(r.parent/'stage87/test87.py'))
orig=r.parent/'stage88/reference/pattern.hdi'
rom=r/'lab91-test.local'
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def cross(pth,variant):
    f=p['f']; rec=p['rec']; start=2048
    roots=[rec(1,59+i*2,2,f'P{i:05d}') for i in range(32)]
    children=[rec(1,start+2+i*1281,1281,f'D{i:05d}') for i in range(33)]
    roots.append(rec(1,start,2+33*1281,'games'))
    f['create'](pth,roots,False)
    mounts=bytearray(512);child=children[-1]
    mounts[:22]=child[:5]+b'\x80'+child[6:10]+b'games '+child[10:]
    mounts[508:510]=struct.pack('<H',p['build']['crc'](mounts[:508]));mounts[510:]=b'\x55\x41'
    if variant=='cross-hole':children[31]=bytes(16)
    if variant=='cross-duplicate':children[31]=children[31][:10]+children[32][10:]
    with pth.open('r+b') as out:
        out.seek(3*512);out.write(mounts)
        out.seek((start+1)*512);out.write(b''.join(children).ljust(1020,b'\0')+b'TRT\xaa')
    return pth
def run(name,variant=None,expect=0,drive=0,lba=67,dest=0x9000,sp=0x8ff0,iff=0,origin=0xa000,fixture=True,missing=False,reads=None):
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp); img=orig
        if variant:img=cross(d/'test.hdi',variant) if variant.startswith('cross-') else p['fixtures'](d/'test.hdi',variant)
        h=sha(img) if not missing else None
        env={**os.environ,'HALF':str(drive),'DEST':str(dest),'SP':str(sp),'IFF':str(iff),'ORIGIN':str(origin)}
        if fixture and not missing:env['ID_CAP_FIXTURE']='1'
        else:env.pop('ID_CAP_FIXTURE',None)
        guest=r/('validator-poly.local' if origin==0xa000 else 'validator-poly-alt.local')
        q=subprocess.run([str(r/'validate-run'),str(rom),'-' if missing else str(img),'0',str(guest)],cwd=d,env=env,text=True,capture_output=True,timeout=120)
        assert q.returncode==0,(name,q.stdout,q.stderr)
        line=q.stdout.splitlines()[-1]
        got=[int(i) for i in re.findall(r'ATA READ LBA=(\d+)',q.stdout)]
        assert f'A={expect:02x} CY={int(expect not in (0,4))} ' in line and f'SP={sp:04x} IX=1234 IY=5c3a IFF={iff}/{iff} ' in line,(name,line,got)
        assert 'UNEXPECTED=0 STUB=37927a' in line and 'FDC=0 ' in line and 'P7=10 ' in line,(name,line)
        g=re.search(r'GATES=(\d+)/(\d+)',line);assert g[1]==g[2],(name,line)
        if variant and variant.startswith('cross-'): allowed=[2,0,32,33,2048,2049]
        elif variant: allowed=[2,0,32,33,65530,65531] if variant=='high-lba' else [2,0,32,33,1024,1025]
        else:allowed=[2,0,63,64,65,66]
        assert got==allowed[:len(got)],(name,got,allowed)
        if reads is not None:assert len(got)==reads,(name,got)
        if expect==0:
            assert got==allowed and f'LBA={lba:08x} ' in line and 'ATA_IDENTIFY=1 ATA_DATA=3584 ' in line,(name,line,got)
        if h:assert sha(img)==h
        print(name,'PASS',line,'LBA',got,flush=True)
cases=[('ref-A',{}),('ref-B',dict(drive=1,lba=1348)),('ref-C-empty',dict(drive=2,expect=4,reads=1)),
 ('ref-D-empty',dict(drive=3,expect=4,reads=1)),('screen',dict(dest=0x4000)),('paged',dict(dest=0xc000)),
 ('former-SP-IFF',dict(sp=0x89f0,iff=1)),('relocated',dict(origin=0xb000)),
 ('stock-missing-capacity',dict(fixture=False,expect=3,reads=0)),('no-hdd',dict(missing=True,expect=2,reads=0)),
 ('overlap-code',dict(dest=0xa100,expect=1,reads=0)),('overlap-stack',dict(sp=0x91f0,expect=1,reads=0)),
 ('bad-drive',dict(drive=4,expect=1,reads=0)),('synthetic',dict(variant='valid',lba=1026)),
 ('high-lba',dict(variant='high-lba',lba=65532)),
 ('cross-valid',dict(variant='cross-valid',lba=2050+32*1281))]
for v in ('invalid-type','invalid-size','invalid-flag','bad-crc','bad-marker'):
    cases.append((v,dict(variant=v,expect=5,reads=1)))
for v in ('invalid-low','overflow','out-of-media','stale-lba','stale-parent','stale-child','root-marker','child-marker','root-overlap','child-overlap','child-size','child-flag','duplicate-child','duplicate-parent','hole-child','mbr-marker','mbr-duplicate','mbr-overlap','mbr-capacity','mbr-short','mbr-service','mbr-type','mbr-flag','child-outside','dirty-child-tail','cross-hole','cross-duplicate'):
    cases.append((v,dict(variant=v,expect=6)))
if __name__=='__main__':
    selected=[(n,k) for n,k in cases if len(sys.argv)==1 or n in sys.argv[1:]]
    errors=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        jobs={pool.submit(run,n,**k):n for n,k in selected}
        for f in concurrent.futures.as_completed(jobs):
            try:f.result()
            except Exception as e:print(jobs[f],'FAIL',repr(e),flush=True);errors.append(jobs[f])
    print('RESULT',len(selected)-len(errors),'/',len(selected),errors)
    if errors:sys.exit(1)
