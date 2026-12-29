"""Real Z80 read-only traversal of MFS root and all active TRD child tables."""
from pathlib import Path
import os,re,runpy,subprocess,tempfile,sys
r=Path(__file__).resolve().parent
f=runpy.run_path(str(r/'test-gap.py'));create,rec,pad,sha=[f[x] for x in ('create','rec','pad','sha')]
def table(records,marker=b'TRT\xaa'):
    return b''.join(records).ljust(1020,b'\0')+marker
trd=rec(1,1024,2564,'trd');a=rec(1,1026,1281,'Disk01');b=rec(1,2307,1281,'Disk02')
trd2=rec(1,65535,1283,'trd2');c=rec(1,65537,1281,'Disk03')
base=[0,32,33];one=base+[1024,1025];two=one+[65535,65536]
good=table([a,b]);good2=table([c])
cases=[
 ('no-trd',[pad,rec(3,1024,512,'isdos')],{},'a6',base),
 ('one-trd',[pad,trd],{1024:good},'a6',one),
 ('two-trd-carry',[pad,trd,trd2],{1024:good,65535:good2},'a6',two),
 ('second-bad-signature',[pad,trd,trd2],{1024:good,65535:good2[:-4]+bytes(4)},'e5',two),
 ('first-bad-signature',[pad,trd,trd2],{1024:bytes(1024),65535:good2},'e5',one),
 ('child-unknown',[pad,trd],{1024:table([a,rec(3,2307,1281,'bad')])},'e4',one),
 ('child-length',[pad,trd],{1024:table([a,rec(1,2307,1280,'bad')])},'e4',one),
 ('child-length-high',[pad,rec(1,1024,70000,'trd')],{1024:table([rec(1,1026,65536+1281,'bad')])},'e4',one),
 ('child-overlap',[pad,trd],{1024:table([a,rec(1,2306,1281,'bad')])},'e4',one),
 ('child-overrun',[pad,trd],{1024:table([a,rec(1,2308,1281,'bad')])},'e4',one),
 ('child-before-data',[pad,trd],{1024:table([rec(1,1025,1281,'bad')])},'e4',one),
 ('child-deleted-gap',[pad,trd],{1024:table([bytes([0])+a[1:],b])},'a6',one),
 ('child-empty',[pad,trd],{1024:table([])},'a6',one),
 ('child-too-small',[pad,rec(1,1024,1,'trd')],{},'e4',base),
 ('child-index-only',[pad,rec(1,1024,2,'trd')],{1024:table([])},'a6',one),
 ('root-late-overlap',[pad,trd,rec(3,3500,512,'bad')],{1024:good},'e4',base),
 ('root-last-slot',[pad]+[rec(3,1024+i*512,512,f'i{i:02}') for i in range(61)]+[trd2],{65535:good2},'a6',base+[65535,65536]),
 ('child-last-slot',[pad,trd],{1024:table([bytes(16)]*62+[a])},'a6',one),
 ('child-last-slot-invalid',[pad,trd],{1024:table([bytes(16)]*62+[rec(1,1026,1280,'bad')])},'e4',one),
]
full_children=[rec(1,1026+i*1281,1281,f'd{i:02}') for i in range(63)]
full_roots=[rec(1,1024+i*2,2,f't{i:02}') for i in range(62)]
reserved=bytearray(trd);reserved[5]=0x5a
cases += [
 ('all-child-active',[pad,rec(1,1024,2+63*1281,'trd')],{1024:table(full_children)},'a6',one),
 ('all-root-trd',[pad]+full_roots,{1024+i*2:table([]) for i in range(62)},'a6',base+list(range(1024,1148))),
]
cases += [
 ('root-reserved-metadata',[pad,bytes(reserved)],{1024:good},'a6',one),
 ('root-beyond-disk',[pad,trd,rec(3,f['cap']-4,512,'bad')],{1024:good},'e4',base),
]
faults=[
 ('ata-child-first',[pad,trd,trd2],{1024:good,65535:good2},'e1',base+[1024],1024),
 ('ata-child-second',[pad,trd,trd2],{1024:good,65535:good2},'e1',one,1025),
 ('ata-second-container',[pad,trd,trd2],{1024:good,65535:good2},'e1',one+[65535],65535),
]
with tempfile.TemporaryDirectory(prefix='mfs-recalc65-') as tmp:
 for name,root,child,want,read_lbas,fail in [(*x,None) for x in cases]+faults:
    if len(sys.argv)>1 and name not in sys.argv[1:]:continue
    d=Path(tmp)/name;d.mkdir();p=d/'drive.hdi';create(p,root,False)
    with p.open('r+b') as fp:
        for lba,data in child.items():fp.seek((lba+1)*512);fp.write(data)
    before=sha(p)
    cmd=[str(r/'gap-run'),str(r/'creator.bin'),str(r/'base-common.bin'),str(p),'0','0','0','','1','0','0','0',str(r/'helper.bin'),'0','0',str(r/'shared.bin')]
    env={**os.environ,'MFS_TEST_RECALC':'1','MFS_TRACE_READS':'1'}
    if fail is not None:env['MFS_RECALC_FAIL_LBA']=str(fail)
    q=subprocess.run(cmd,cwd=d,env=env,capture_output=True,text=True,timeout=30)
    if fail is not None:assert f'INJECT ATA ERR LBA={fail}' in q.stdout
    reads=[int(x) for x in re.findall(r'READ LBA=(\d+)',q.stdout)]
    assert q.returncode==0 and 'STATUS='+want in q.stdout and 'writes=0 verified=0' in q.stdout and reads==read_lbas,(name,q.stdout,q.stderr,read_lbas)
    assert sha(p)==before
    print(name,want,'reads='+str(reads),'0 writes; full HDI identical',flush=True)
    p.unlink()
