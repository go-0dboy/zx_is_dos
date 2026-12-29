"""Extend Lab53 ProfROM Recalc observations; no real devices or user images.

Usage: python3 test-recalc-reference.py /path/to/stage53
Run build-recalc-reference.sh with the same argument first.
Stage53 supplies the original ProfROM emulator harness and the synthetic blank
HDI created by its init-reference.py. All modifications are disposable clones.
"""
from pathlib import Path
import concurrent.futures, hashlib, json, os, re, struct, subprocess, sys, tempfile
r=Path(sys.argv[1]).resolve()
rom=r/'private/ProfRomZS256_v4n.rom';src=r/'ref-init/blank.hdi'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(rom)=='307e1099f34a8ad32bb21dc396d03070e7f2b4b67dbb7c9d24b91801992c6d45'
src_hash=sha(src)
exe=Path(__file__).resolve().parent/'private/reference-recalc'
assert exe.is_file()
assert src.stat().st_size==(980*16*32+1)*512
def rec(t,start,n,name):
    return bytes([t])+struct.pack('<I',start)+b'\0'+struct.pack('<I',n)+name.encode().ljust(6,b' ')
def table(records,marker):
    return b''.join(records).ljust(1024-len(marker),b'\0')+marker
pad=rec(4,34,990,'pad');trd=rec(1,1024,1283,'trd');isdos=rec(3,2307,512,'isdos')
root=table([pad,trd,isdos],b'T\xaa')
child=table([rec(1,1026,1281,'Disk01')],b'TRT\xaa')
# Include one initialized TRD filesystem service sector in the HDI payload.
# It is not needed for the ordinary root-table check; a changed child
# descriptor or a service-sector read is explicitly observable in the trace.
media=bytearray(655360)
media[2273:2281]=bytes([0,1,22,0,240,9,16,0]);media[2293:2301]=b'RECALC64'
badchild=child[:-4]+bytes(4)
wronglen=table([rec(1,1026,1280,'Disk01')],b'TRT\xaa')
reserved=bytearray(root);reserved[21]=0x5a;reserved[1020:1022]=b'\x3c\xc3'
outside=table([pad,trd,rec(3,980*16*32-4,512,'bad')],b'T\xaa')
cases=[
    ('trd-valid-child',root,child),
    ('trd-bad-child-signature',root,badchild),
    ('trd-wrong-child-length',root,wronglen),
    ('root-reserved-fields',bytes(reserved),child),
    ('root-beyond-disk',outside,child),
]
keys='E.~.h,p,E,v,E,.,v,v,v,E,.,y,E,.'
with tempfile.TemporaryDirectory(prefix='mfs-recalc64-') as tmp:
    work=Path(tmp)
    def run(item):
        name,root,child=item;d=work/name;d.mkdir()
        p=d/'clone.hdi';subprocess.run(['cp','--sparse=always',src,p],check=True)
        with p.open('r+b') as f:
            for lba,data in ((32,root),(1024,child),(1027,media)):
                f.seek((lba+1)*512);f.write(data)
        before=sha(p)
        orig=d/'before.hdi';subprocess.run(['cp','--sparse=always',p,orig],check=True)
        with (d/'run.log').open('w') as o,(d/'ata.log').open('w') as e:
            q=subprocess.run([str(exe),'scorp-keys',str(rom),'0','3000000','screen.ppm',str(p),'0',keys],cwd=d,env={**os.environ,'SC25_MENU':'1','SCORP_NEMO':'1'},stdout=o,stderr=e,timeout=180)
        assert q.returncode in (0,86),(name,q.returncode)
        log=(d/'ata.log').read_text()
        writes=[dict(lba=int(a),count=int(b),phase=int(c)) for a,b,c in re.findall(r'SC25 ATA WRITE lba=(\d+) count=(\d+) phase=(\d+)',log)]
        reads=[dict(lba=int(a),count=int(b),phase=int(c)) for a,b,c in re.findall(r'SC25 ATA READ lba=(\d+) count=(\d+) phase=(\d+)',log)]
        after=sha(p)
        changed=[]
        with orig.open('rb') as a,p.open('rb') as b:
            off=0
            while x:=a.read(1048576):
                y=b.read(len(x));assert len(y)==len(x)
                if x!=y:
                    for i in range(0,len(x),512):
                        if x[i:i+512]!=y[i:i+512]:changed.append((off+i)//512-1)
                off+=len(x)
            assert not b.read(1)
        assert (not changed)==(before==after)
        with p.open('rb') as f:
            f.seek(33*512);root_after=f.read(1024)
            f.seek(1025*512);child_after=f.read(1024)
        return dict(case=name,exit=q.returncode,write_guard_blocked=q.returncode==86,full_hdi_identical=(after==before),root_identical=root_after==root,child_identical=child_after==child,changed_lbas=changed,root_after=root_after.hex() if root_after!=root else None,child_before=child.hex() if child_after!=child else None,child_after=child_after.hex() if child_after!=child else None,writes=writes,recalc_reads=[x for x in reads if x['phase']==26],before_sha256=before,after_sha256=after)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(run,cases))
assert sha(src)==src_hash
print(json.dumps(dict(source_sha256=src_hash,cases=results),indent=2))
